"""Clean rerun of the extension cohort and the seed 1234 control into a new directory.

Run with the locked venv, bytecode and user site off:
  PYTHONDONTWRITEBYTECODE=1 PYTHONNOUSERSITE=1 environment/.venv/bin/python -B scripts/rerun_clean.py <out_dir>
Calls the sealed src/hcp.py exactly as run_extension.py and run_baseline.py do. Refuses to reuse out_dir.
"""
import json
import os
import sys
import time

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(PKG, "src"))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(PKG)), "toolkit"))

import numpy as np  # noqa: E402
import scipy  # noqa: E402
from prt.integrity import check_seal  # noqa: E402

import hcp  # noqa: E402

SEEDS = list(range(20001, 20043))


def main():
    out = os.path.abspath(sys.argv[1])
    changed = check_seal(PKG)
    if changed:
        raise SystemExit(f"sealed files changed: {changed}; refusing to run")
    os.makedirs(out, exist_ok=False)
    t0 = time.time()
    rows = []
    for seed in SEEDS:
        beta, trials = hcp.notebook_replay(seed=seed, n_trial=50)
        rows.append({"seed": seed, "beta": beta.tolist(), "trials": trials, "summary": hcp.summarise(trials)})
    with open(os.path.join(out, "draws.json"), "x") as f:
        json.dump({"seeds": SEEDS, "n_trial": 50, "rows": rows}, f)
    beta, trials = hcp.notebook_replay(seed=1234)
    with open(os.path.join(out, "control.json"), "x") as f:
        json.dump({"seed": 1234, "beta": beta.tolist(), "summary": hcp.summarise(trials), "trials": trials}, f)
    with open(os.path.join(out, "meta.json"), "x") as f:
        json.dump({"seconds": round(time.time() - t0, 2), "python": sys.version.split()[0], "numpy": np.__version__,
                   "scipy": scipy.__version__, "executable": sys.executable,
                   "dont_write_bytecode": sys.dont_write_bytecode, "no_user_site": sys.flags.no_user_site}, f, indent=1)


if __name__ == "__main__":
    main()
