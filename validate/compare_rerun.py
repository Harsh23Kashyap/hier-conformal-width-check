"""Compare the clean rerun in results/rerun-1/ with the first outputs; writes results/rerun.json once.

Optional arguments: a run directory (default results/rerun-1) and an output file (default results/rerun.json),
so a later comparison writes its own record and never touches the first one.

Rule from PROTOCOL.md: every per-draw summary within 1e-9 absolute. Per-trial values, fitted
coefficients, the seed 1234 control and the recomputed endpoint are compared with the same tolerance.
"""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from validate_extension import METHODS, recompute  # noqa: E402

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TOL = 1e-9


def load(rel):
    with open(os.path.join(PKG, rel)) as f:
        return json.load(f)


def walk(a, b, path, diffs, counter):
    if isinstance(a, dict):
        if set(a) != set(b):
            diffs.append({"path": path, "issue": "keys differ"})
            return
        for k in a:
            walk(a[k], b[k], f"{path}.{k}", diffs, counter)
    elif isinstance(a, list):
        if len(a) != len(b):
            diffs.append({"path": path, "issue": f"length {len(a)} vs {len(b)}"})
            return
        for i, (x, y) in enumerate(zip(a, b)):
            walk(x, y, f"{path}[{i}]", diffs, counter)
    elif isinstance(a, (int, float)) and not isinstance(a, bool):
        counter[0] += 1
        if abs(a - b) > TOL:
            diffs.append({"path": path, "first": a, "rerun": b, "abs_diff": abs(a - b)})
    elif a != b:
        diffs.append({"path": path, "first": a, "rerun": b})


def main():
    run_dir = sys.argv[1] if len(sys.argv) > 1 else "results/rerun-1"
    out_rel = sys.argv[2] if len(sys.argv) > 2 else "results/rerun.json"
    out_path = os.path.join(PKG, out_rel)
    if os.path.exists(out_path):
        raise SystemExit(f"{out_rel} exists; a comparison record is never edited")
    first, again = load("results/extension/draws.json"), load(f"{run_dir}/draws.json")
    base, base_trials, control = load("results/baseline/baseline.json"), load("results/baseline/per_trial.json"), load(f"{run_dir}/control.json")
    endpoint = load("results/extension/endpoint.json")
    meta = load(f"{run_dir}/meta.json")

    diffs, n = [], [0]
    walk(first["seeds"], again["seeds"], "draws.seeds", diffs, n)
    walk(first["rows"], again["rows"], "draws.rows", diffs, n)
    walk(base["summary"], control["summary"], "control.summary", diffs, n)
    walk(base["beta"], control["beta"], "control.beta", diffs, n)
    walk(base_trials, control["trials"], "control.trials", diffs, n)
    rec = recompute(again)
    for m in METHODS:
        for k, v in endpoint["methods"][m].items():
            walk(v, rec["methods"][m][k], f"endpoint.methods.{m}.{k}", diffs, n)
    walk(endpoint["ordering_fraction"], rec["ordering_fraction"], "endpoint.ordering_fraction", diffs, n)

    pkg = "../projects/study-017"
    record = {
        "label": "clean rerun",
        "environment": (f"same locked venv environment/.venv from environment/uv.lock (Python {meta['python']}, numpy {meta['numpy']}, "
                        f"scipy {meta['scipy']}), no new environment build; PYTHONDONTWRITEBYTECODE=1, python -B, "
                        "PYTHONNOUSERSITE=1, PYTHONPYCACHEPREFIX set to an empty directory so no existing .pyc was read, "
                        "PIP_NO_CACHE_DIR=1, UV_NO_CACHE=1"),
        "commands": [
            f"cd toolkit && python3 -m prt heavy -- /usr/bin/env PYTHONDONTWRITEBYTECODE=1 PYTHONNOUSERSITE=1 PYTHONPYCACHEPREFIX=/tmp/s017-nopyc-empty PIP_NO_CACHE_DIR=1 UV_NO_CACHE=1 {pkg}/environment/.venv/bin/python -B {pkg}/scripts/rerun_clean.py {pkg}/{run_dir}",
            f"python3 -B projects/study-017/validate/compare_rerun.py {run_dir} {out_rel}",
        ],
        "commands_run_from": "the professor-research root (toolkit/ and projects/ side by side)",
        "rerun_dir": run_dir,
        "rerun_seconds": meta["seconds"],
        "scope": "4 of 4 methods over 42 of 42 cohort draws (2100 trials each), plus the seed 1234 control (500 trials, 4 methods)",
        "compared": ["draws.seeds", "draws.rows[*].seed", "draws.rows[*].beta", "draws.rows[*].trials[*][method]",
                     "draws.rows[*].summary[method].{coverage,coverage_se,width,width_se}",
                     "control.summary", "control.beta", "control.trials (results/baseline/per_trial.json)",
                     "endpoint.methods[method].* recomputed by validate/validate_extension.py from the rerun draws",
                     "endpoint.ordering_fraction"],
        "numbers_compared": n[0],
        "excluded_fields": ["timings (progress.jsonl seconds, run seconds)", "baseline.json versions and checks (not rerun outputs)"],
        "tolerances": {"all numeric fields": f"absolute {TOL}", "strings and verdicts": "exact"},
        "matched": not diffs,
        "differences": diffs[:50],
        "n_differences": len(diffs),
    }
    with open(out_path, "x") as f:
        json.dump(record, f, indent=1)
    print(json.dumps({"matched": record["matched"], "numbers_compared": n[0], "n_differences": len(diffs)}))


if __name__ == "__main__":
    main()
