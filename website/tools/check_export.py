"""Check a draw report exported from the site against the shipped data and the raw draws.

Usage: python3 website/tools/check_export.py <export.json>   (run from the package folder)
Exit 0 when the report's provenance and every number tie back; exit 1 with the reasons otherwise.
"""
import hashlib
import json
import os
import sys

SITE = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
PKG = os.path.dirname(SITE)


def load_data():
    for rel in ("dist/data.json", "public/data.json"):
        path = os.path.join(SITE, rel)
        if os.path.exists(path):
            return json.load(open(path))
    raise SystemExit("no data.json in website/dist or website/public")


def main(path):
    report = json.load(open(path))
    data = load_data()
    problems = []
    body = {k: v for k, v in data.items() if k != "data_sha256"}
    if hashlib.sha256(json.dumps(body, sort_keys=True).encode()).hexdigest() != data["data_sha256"]:
        problems.append("data.json does not match its own data_sha256")
    for key in ("schema", "package_version", "data_sha256"):
        if report.get(key) != data.get(key):
            problems.append(f"{key} {report.get(key)!r} does not match data.json")
    known = {c["id"] for c in data["claims"]}
    if not report.get("claim_ids") or not set(report["claim_ids"]) <= known:
        problems.append("claim_ids missing or not in data.json")
    draw = next((d for d in data["draws"] if d["seed"] == report.get("seed")), None)
    if draw is None:
        problems.append(f"seed {report.get('seed')!r} is not one of the {len(data['draws'])} draws")
    else:
        for key in ("intercept", "slope", "n_trials"):
            if report.get(key) != draw[key]:
                problems.append(f"{key} differs from data.json")
        for m in data["methods"]:
            got = report.get("methods", {}).get(m)
            if got is None:
                problems.append(f"method {m} missing")
                continue
            for field in ("coverage", "width"):
                if got.get(field) != draw["methods"][m][field]:
                    problems.append(f"{m} {field} differs from data.json")
            for ref in ("table1", "notebook", "ours"):
                if got.get(ref) != data["references"][ref][m]:
                    problems.append(f"{m} {ref} reference differs from data.json")
        raw_path = os.path.join(PKG, data["draws_source"]["path"])
        if os.path.exists(raw_path):
            if hashlib.sha256(open(raw_path, "rb").read()).hexdigest() != data["draws_source"]["sha256"]:
                problems.append("draws.json hash differs from data.json")
            row = next(r for r in json.load(open(raw_path))["rows"] if r["seed"] == draw["seed"])
            n = len(row["trials"])
            for m in data["methods"]:
                width = sum(t[m][1] for t in row["trials"]) / n
                if abs(width - report["methods"][m]["width"]) > 1e-12:
                    problems.append(f"{m} width does not recompute from draws.json")
    for p in problems:
        print("FAIL", p)
    print("export check", "FAIL" if problems else "PASS", f"seed {report.get('seed')}")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1]))
