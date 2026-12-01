"""Development slice for the discriminating-power check: 8 training draws (seeds 9001 to 9008), 50 trials each."""
import json
import os
import sys

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(PKG, "src"))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(PKG)), "toolkit"))

import numpy as np  # noqa: E402
from prt.integrity import open_new  # noqa: E402

import hcp  # noqa: E402

rows = []
for seed in range(9001, 9009):
    beta, trials = hcp.notebook_replay(seed=seed, n_trial=50)
    rows.append({"seed": seed, "beta": beta.tolist(), "summary": hcp.summarise(trials)})
out = {"label": "development slice", "seeds": [r["seed"] for r in rows], "n_trial": 50, "rows": rows}
for m in hcp.METHODS:
    w = np.array([r["summary"][m]["width"] for r in rows])
    c = np.array([r["summary"][m]["coverage"] for r in rows])
    out[m] = {"width_mean": float(w.mean()), "width_sd_between": float(w.std(ddof=1)),
              "width_se_within_mean": float(np.mean([r["summary"][m]["width_se"] for r in rows])),
              "coverage_mean": float(c.mean()), "coverage_sd_between": float(c.std(ddof=1)),
              "coverage_se_within_mean": float(np.mean([r["summary"][m]["coverage_se"] for r in rows]))}
with open_new(os.path.join(PKG, "results", "dev", "dev_slice.json")) as f:
    json.dump(out, f, indent=1)
print(json.dumps({m: out[m] for m in hcp.METHODS}, indent=1))
print([(r["seed"], round(r["summary"]["HCP"]["width"], 3), round(r["summary"]["HCP"]["coverage"], 3), [round(b, 3) for b in r["beta"]]) for r in rows])
