"""Sealed evaluation run: R=42 independent training draws (seeds 20001 to 20042), 50 calibration trials each.

Checks the seal first and refuses to overwrite results/extension/.
"""
import json
import os
import sys
import time

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(PKG, "src"))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(PKG)), "toolkit"))

from prt.integrity import append_progress, check_seal, open_new  # noqa: E402

import hcp  # noqa: E402

SEEDS = list(range(20001, 20043))
N_TRIAL = 50
OUT = os.path.join(PKG, "results", "extension")


def require_seal(pkg=PKG):
    if not os.path.exists(os.path.join(pkg, "results", "freeze.json")):
        raise SystemExit("no seal at results/freeze.json; refusing to run")
    changed = check_seal(pkg)
    if changed:
        raise SystemExit(f"sealed files changed: {changed}; refusing to run")


def main():
    require_seal()
    if os.path.exists(os.path.join(OUT, "draws.json")):
        raise SystemExit("results/extension/draws.json exists; refusing to overwrite")
    progress = os.path.join(OUT, "progress.jsonl")
    os.makedirs(OUT, exist_ok=True)
    rows = []
    for seed in SEEDS:
        t0 = time.time()
        beta, trials = hcp.notebook_replay(seed=seed, n_trial=N_TRIAL)
        row = {"seed": seed, "beta": beta.tolist(), "trials": trials, "summary": hcp.summarise(trials)}
        rows.append(row)
        append_progress(progress, {"seed": seed, "seconds": round(time.time() - t0, 3), "hcp_width": row["summary"]["HCP"]["width"]})
    with open_new(os.path.join(OUT, "draws.json")) as f:
        json.dump({"seeds": SEEDS, "n_trial": N_TRIAL, "rows": rows}, f)


if __name__ == "__main__":
    main()
