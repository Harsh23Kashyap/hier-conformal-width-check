"""Released-output replay of Simulation_1.ipynb (K=20, N=2). Writes results/baseline/ once; refuses to overwrite."""
import json
import os
import sys
import time

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(PKG, "src"))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(PKG)), "toolkit"))

import numpy as np  # noqa: E402
import scipy  # noqa: E402
from prt.integrity import open_new  # noqa: E402

import hcp  # noqa: E402

RELEASED = {
    "HCP": (0.8553, 0.0034, 5.4151, 0.0488),
    "Pooling CDFs": (0.7658, 0.0042, 4.3578, 0.0429),
    "Double Conformal": (0.894, 0.0031, 5.7489, 0.0527),
    "Subsampling Once": (0.8177, 0.0048, 4.8216, 0.0564),
}
TABLE1_COVERAGE = {"HCP": 0.8562, "Pooling CDFs": 0.7620, "Double Conformal": 0.8937, "Subsampling Once": 0.8151}


def main():
    out_dir = os.path.join(PKG, "results", "baseline")
    started = time.time()
    beta, trials = hcp.notebook_replay(seed=1234)
    summ = hcp.summarise(trials)
    checks = []
    for m, ref in RELEASED.items():
        s = summ[m]
        ours = (s["coverage"], s["coverage_se"], s["width"], s["width_se"])
        diffs = [abs(a - b) for a, b in zip(ours, ref)]
        checks.append({"name": f"released {m}", "ok": max(diffs) <= 0.0006, "max_abs_diff": max(diffs)})
        d = abs(s["coverage"] - TABLE1_COVERAGE[m])
        checks.append({"name": f"table1 coverage {m}", "ok": d <= 0.01, "abs_diff": d})
    c = {m: summ[m]["coverage"] for m in hcp.METHODS}
    w = {m: summ[m]["width"] for m in hcp.METHODS}
    checks.append({"name": "coverage ordering", "ok": c["Double Conformal"] > c["HCP"] > c["Subsampling Once"] > c["Pooling CDFs"] and c["Pooling CDFs"] < 0.8})
    checks.append({"name": "width ordering", "ok": min(w, key=w.get) == "Pooling CDFs" and max(w, key=w.get) == "Double Conformal"})
    record = {
        "label": "released-output replay",
        "seed": 1234, "K0": 10, "K1": 10, "N": 2, "n_trial": 500, "M": 1000, "alpha": 0.2,
        "beta": beta.tolist(), "summary": summ, "checks": checks,
        "all_ok": all(x["ok"] for x in checks),
        "versions": {"python": sys.version.split()[0], "numpy": np.__version__, "scipy": scipy.__version__},
        "seconds": round(time.time() - started, 2),
    }
    with open_new(os.path.join(out_dir, "baseline.json")) as f:
        json.dump(record, f, indent=1)
    with open_new(os.path.join(out_dir, "per_trial.json")) as f:
        json.dump(trials, f)
    print(json.dumps({"all_ok": record["all_ok"], "summary": summ, "checks": checks}, indent=1))


if __name__ == "__main__":
    main()
