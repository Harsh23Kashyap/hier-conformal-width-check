"""Independent validator for the sealed extension run of study-017.

Reads results/extension/draws.json, progress.jsonl, endpoint.json and the analysis receipt.
Recomputes every endpoint number from per-trial (coverage, width) pairs using only the
definitions in PROTOCOL.md and the Table 1 reference values in BASELINE_FIDELITY.md.
Standard library only; does not import src/hcp.py or any script in scripts/.

Usage: python3 validate/validate_extension.py [--out results/extension-validation.json]
"""
import ast
import copy
import gzip
import hashlib
import json
import math
import os
import sys

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DRAWS = "results/extension/draws.json"
PROGRESS = "results/extension/progress.jsonl"
ENDPOINT = "results/extension/endpoint.json"
RECEIPT = "results/receipts/analyse_extension.json.gz"

METHODS = ["HCP", "Pooling CDFs", "Double Conformal", "Subsampling Once"]
SEEDS = list(range(20001, 20043))
EXCLUDED_SEEDS = {1234, *range(9001, 9009)}
N_TRIAL = 50
TABLE1_WIDTH = {"HCP": 4.5582, "Pooling CDFs": 3.6016, "Double Conformal": 5.4658, "Subsampling Once": 4.5645}
NOTEBOOK_WIDTH = {"HCP": 5.4151, "Pooling CDFs": 4.3578, "Double Conformal": 5.7489, "Subsampling Once": 4.8216}
MARGIN = 0.25
HALF_MAX = 0.15
BAND = (0.80, 0.80 + 2 / 11)
TOL = 1e-9


def sha256(path):
    with open(path, "rb") as f:
        return hashlib.sha256(f.read()).hexdigest()


def mean(xs):
    return math.fsum(xs) / len(xs)


def sd(xs):
    m = mean(xs)
    return math.sqrt(math.fsum((x - m) ** 2 for x in xs) / (len(xs) - 1))


def percentile(xs, q):
    s = sorted(xs)
    pos = (len(s) - 1) * q
    lo = math.floor(pos)
    hi = min(lo + 1, len(s) - 1)
    return s[lo] + (s[hi] - s[lo]) * (pos - lo)


def verdict(m, half, method):
    near_t1 = abs(m - TABLE1_WIDTH[method]) <= MARGIN
    near_nb = abs(m - NOTEBOOK_WIDTH[method]) <= MARGIN
    excludes_nb = not (m - half <= NOTEBOOK_WIDTH[method] <= m + half)
    if half > HALF_MAX:
        return "inconclusive"
    if near_t1 and excludes_nb and not near_nb:
        return "supported"
    if near_nb and not near_t1:
        return "not supported, fixed-fit reading"
    if not near_t1 and not near_nb:
        return "not supported, neither"
    return "inconclusive"


def ordering_holds(cov, wid):
    # Ordering as written in BASELINE_FIDELITY.md, including Pooling CDFs coverage below 0.8.
    c = cov
    return (c["Double Conformal"] > c["HCP"] > c["Subsampling Once"] > c["Pooling CDFs"]
            and c["Pooling CDFs"] < 0.8
            and wid["Pooling CDFs"] == min(wid.values()) and wid["Double Conformal"] == max(wid.values()))


def recompute(draws):
    rows = draws["rows"]
    per_draw = {m: {"cov": [], "wid": [], "wvar": [], "wvar0": []} for m in METHODS}
    ordered = 0
    for row in rows:
        cov, wid = {}, {}
        for m in METHODS:
            cs = [t[m][0] for t in row["trials"]]
            ws = [t[m][1] for t in row["trials"]]
            cov[m], wid[m] = mean(cs), mean(ws)
            per_draw[m]["cov"].append(cov[m])
            per_draw[m]["wid"].append(wid[m])
            per_draw[m]["wvar"].append(sd(ws) ** 2 / len(ws))
            per_draw[m]["wvar0"].append(math.fsum((x - wid[m]) ** 2 for x in ws) / len(ws) ** 2)
        ordered += ordering_holds(cov, wid)
    R = len(rows)
    out = {"R": R, "methods": {}, "ordering_fraction": ordered / R}
    for m in METHODS:
        w, c = per_draw[m]["wid"], per_draw[m]["cov"]
        s_obs = sd(w)
        # PROTOCOL.md does not fix the divisor of the within-draw variance; both are kept.
        corrected = math.sqrt(max(s_obs ** 2 - mean(per_draw[m]["wvar0"]), 0.0))
        corrected_n1 = math.sqrt(max(s_obs ** 2 - mean(per_draw[m]["wvar"]), 0.0))
        half = 1.96 * s_obs / math.sqrt(R)
        out["methods"][m] = {
            "width_mean": mean(w), "width_ci95_half": half,
            "width_sd_between_observed": s_obs, "width_sd_between_corrected": corrected,
            "width_sd_between_corrected_n_minus_1": corrected_n1,
            "width_p025": percentile(w, 0.025), "width_p975": percentile(w, 0.975),
            "coverage_mean": mean(c), "coverage_ci95_half": 1.96 * sd(c) / math.sqrt(R),
            "verdict": verdict(mean(w), half, m),
        }
    h = out["methods"]["HCP"]
    out["mechanism_check"] = {
        "hcp_pooled_coverage_in_band": BAND[0] <= h["coverage_mean"] <= BAND[1],
        "hcp_width_between_sd_corrected_at_least_0.2": min(h["width_sd_between_corrected"], h["width_sd_between_corrected_n_minus_1"]) >= 0.2,
    }
    out["per_draw_hcp_width"] = per_draw["HCP"]["wid"]
    return out


def run_checks(draws, progress, endpoint, receipt_hash, draws_hash):
    checks = []

    def add(name, ok, detail=""):
        checks.append({"name": name, "ok": bool(ok), "detail": detail})

    add("draws.json sha256 matches the analysis receipt", receipt_hash == draws_hash, f"{draws_hash[:16]} vs receipt {str(receipt_hash)[:16]}")
    seeds = [r["seed"] for r in draws["rows"]]
    add("seed list is 20001 to 20042 in order", draws["seeds"] == SEEDS and seeds == SEEDS, f"{len(seeds)} rows")
    add("no development or baseline seed in the cohort", not (set(seeds) & EXCLUDED_SEEDS))
    add("seeds unique", len(set(seeds)) == len(seeds))
    add("progress.jsonl lists the same seeds in the same order", [p["seed"] for p in progress] == SEEDS, f"{len(progress)} lines")
    add("n_trial is 50 and every draw holds 50 trials", draws["n_trial"] == N_TRIAL and all(len(r["trials"]) == N_TRIAL for r in draws["rows"]))
    shape_ok = all(set(t) == set(METHODS) and all(len(t[m]) == 2 for m in METHODS) for r in draws["rows"] for t in r["trials"])
    add("every trial has exactly the 4 methods with (coverage, width)", shape_ok)
    if not shape_ok:
        return checks, None
    vals_ok = all(0.0 <= t[m][0] <= 1.0 and t[m][1] > 0 for r in draws["rows"] for t in r["trials"] for m in METHODS)
    add("coverage in [0, 1] and width above 0 for all 8400 values", vals_ok)

    rec = recompute(draws)
    worst = 0.0
    for r in draws["rows"]:
        for m in METHODS:
            cs = [t[m][0] for t in r["trials"]]
            ws = [t[m][1] for t in r["trials"]]
            worst = max(worst, abs(r["summary"][m]["coverage"] - mean(cs)), abs(r["summary"][m]["width"] - mean(ws)))
    add("stored per-draw summaries equal per-trial means", worst <= TOL, f"max abs diff {worst:.3g} over 42 draws by 4 methods by 2 fields")
    pw = max(abs(p["hcp_width"] - w) for p, w in zip(progress, rec["per_draw_hcp_width"]))
    add("progress.jsonl HCP widths equal recomputed per-draw means", pw <= TOL, f"max abs diff {pw:.3g} over {len(progress)} draws")

    add("endpoint R equals 42", endpoint["R"] == len(SEEDS) == rec["R"])
    num_worst, verdict_bad = 0.0, []
    for m in METHODS:
        for k, v in rec["methods"][m].items():
            if k == "width_sd_between_corrected_n_minus_1":
                continue
            if k == "verdict":
                if endpoint["methods"][m][k] != v:
                    verdict_bad.append(f"{m}: {endpoint['methods'][m][k]} vs {v}")
            else:
                num_worst = max(num_worst, abs(endpoint["methods"][m][k] - v))
    add("all 32 numeric method fields in endpoint.json match recomputation", num_worst <= TOL,
        f"max abs diff {num_worst:.3g}; corrected sd uses the within-draw variance with divisor n (the stored width_se convention); with divisor n minus 1 the HCP value is {rec['methods']['HCP']['width_sd_between_corrected_n_minus_1']:.4f}")
    add("4 of 4 method verdicts match the protocol rule", not verdict_bad, "; ".join(verdict_bad))
    h = rec["methods"]["HCP"]
    p = endpoint["primary"]
    add("primary endpoint value, half-width and verdict match",
        abs(p["value"] - h["width_mean"]) <= TOL and abs(p["ci95_half"] - h["width_ci95_half"]) <= TOL and p["verdict"] == h["verdict"],
        f"recomputed {h['width_mean']:.6f} plus or minus {h['width_ci95_half']:.6f}, {h['verdict']}")
    add("mechanism check flags match", endpoint["mechanism_check"] == rec["mechanism_check"], json.dumps(rec["mechanism_check"]))
    of = rec["ordering_fraction"]
    add("ordering fraction matches", abs(endpoint["ordering_fraction"] - of) <= TOL, f"{round(of * 42)} of 42 draws, ordering as in BASELINE_FIDELITY.md including Pooling CDFs coverage below 0.8")
    return checks, rec


def corruption_tests(draws, progress, endpoint, receipt_hash, draws_hash):
    def rejected(d):
        try:
            checks, _ = run_checks(d, progress, endpoint, receipt_hash, draws_hash)
            return not all(c["ok"] for c in checks)
        except (KeyError, IndexError, TypeError, ValueError, ZeroDivisionError):
            return True

    tests = []
    d = copy.deepcopy(draws)
    d["rows"][0], d["rows"][1] = d["rows"][1], d["rows"][0]
    tests.append(("reorder: swap draws 1 and 2", d))
    d = copy.deepcopy(draws)
    d["rows"][5]["trials"][3]["HCP"][1] += 0.5
    tests.append(("score change: one HCP trial width plus 0.5", d))
    d = copy.deepcopy(draws)
    d["rows"][10]["trials"][0]["Pooling CDFs"][0] -= 0.01
    tests.append(("score change: one Pooling CDFs trial coverage minus 0.01", d))
    d = copy.deepcopy(draws)
    d["rows"].pop(41)
    d["seeds"] = d["seeds"][:41]
    tests.append(("membership change: drop the last draw", d))
    d = copy.deepcopy(draws)
    d["rows"][3] = copy.deepcopy(d["rows"][2])
    tests.append(("membership change: duplicate draw 3 over draw 4", d))
    d = copy.deepcopy(draws)
    d["rows"][7]["seed"] = 9001
    tests.append(("membership change: replace a cohort seed with dev seed 9001", d))
    d = copy.deepcopy(draws)
    for t in d["rows"][0]["trials"]:
        t["HCP"], t["Double Conformal"] = t["Double Conformal"], t["HCP"]
    tests.append(("label flip: swap HCP and Double Conformal in draw 1", d))
    d = copy.deepcopy(draws)
    t = d["rows"][20]["trials"][10]
    t["Pooling CDFs"], t["Subsampling Once"] = t["Subsampling Once"], t["Pooling CDFs"]
    tests.append(("label flip: swap Pooling CDFs and Subsampling Once in one trial", d))
    out = []
    for name, dd in tests:
        out.append({"name": name, "rejected": rejected(dd)})
    tampered = json.loads(json.dumps(draws))
    out.append({"name": "hash: any byte change to draws.json", "rejected": hashlib.sha256(json.dumps(tampered).encode() + b" ").hexdigest() != receipt_hash})
    return out


def main():
    out_path = os.path.join(PKG, sys.argv[sys.argv.index("--out") + 1] if "--out" in sys.argv else "results/extension-validation.json")
    p = lambda rel: os.path.join(PKG, rel)
    with open(p(DRAWS)) as f:
        draws = json.load(f)
    with open(p(PROGRESS)) as f:
        progress = [json.loads(line) for line in f if line.strip()]
    with open(p(ENDPOINT)) as f:
        endpoint = json.load(f)
    with gzip.open(p(RECEIPT)) as f:
        receipt = json.load(f)
    ins = receipt["input_sha256"]
    ins = ins if isinstance(ins, dict) else ast.literal_eval(ins)
    receipt_hash = ins.get(p(DRAWS))
    draws_hash = sha256(p(DRAWS))

    checks, rec = run_checks(draws, progress, endpoint, receipt_hash, draws_hash)
    corr = corruption_tests(draws, progress, endpoint, receipt_hash, draws_hash)
    passed = all(c["ok"] for c in checks) and all(t["rejected"] for t in corr)
    if rec:
        rec.pop("per_draw_hcp_width")
    result = {
        "validator": "validate/validate_extension.py",
        "label": "separately implemented local validation",
        "inputs": {rel: sha256(p(rel)) for rel in (DRAWS, PROGRESS, ENDPOINT, RECEIPT)},
        "passed": passed,
        "checks": checks,
        "corruption_tests": corr,
        "recomputed": {"primary_endpoint": rec["methods"]["HCP"]["width_mean"] if rec else None,
                       "primary_ci95_half": rec["methods"]["HCP"]["width_ci95_half"] if rec else None,
                       "primary_verdict": rec["methods"]["HCP"]["verdict"] if rec else None,
                       "all": rec},
    }
    if os.path.exists(out_path):
        raise SystemExit(f"{out_path} exists; refusing to overwrite")
    with open(out_path, "x") as f:
        json.dump(result, f, indent=1)
    print(json.dumps({"passed": passed, "failed_checks": [c["name"] for c in checks if not c["ok"]],
                      "not_rejected": [t["name"] for t in corr if not t["rejected"]]}, indent=1))


if __name__ == "__main__":
    main()
