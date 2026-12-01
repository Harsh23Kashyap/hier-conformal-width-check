"""Primary endpoint and secondary measures from results/extension/draws.json, per PROTOCOL.md."""
import json
import math
import os
import sys

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(PKG)), "toolkit"))

import numpy as np  # noqa: E402
from prt.integrity import open_new  # noqa: E402

METHODS = ("HCP", "Pooling CDFs", "Double Conformal", "Subsampling Once")
TABLE1_WIDTH = {"HCP": 4.5582, "Pooling CDFs": 3.6016, "Double Conformal": 5.4658, "Subsampling Once": 4.5645}
NOTEBOOK_WIDTH = {"HCP": 5.4151, "Pooling CDFs": 4.3578, "Double Conformal": 5.7489, "Subsampling Once": 4.8216}
MARGIN = 0.25
HALF_WIDTH_FLOOR = 0.15
COVERAGE_BAND = (0.80, 0.80 + 2 / 11)


def classify(mean, half, table1, notebook):
    if half > HALF_WIDTH_FLOOR:
        return "inconclusive"
    near_t1 = abs(mean - table1) <= MARGIN
    near_nb = abs(mean - notebook) <= MARGIN
    if near_t1 and not near_nb and not (mean - half <= notebook <= mean + half):
        return "supported"
    if near_nb and not near_t1:
        return "not supported: matches the notebook's fixed fit"
    if not near_t1 and not near_nb:
        return "not supported: matches neither"
    return "inconclusive"


def ordering_holds(s):
    c = {m: s[m]["coverage"] for m in METHODS}
    w = {m: s[m]["width"] for m in METHODS}
    return (c["Double Conformal"] > c["HCP"] > c["Subsampling Once"] > c["Pooling CDFs"] and c["Pooling CDFs"] < 0.8
            and min(w, key=w.get) == "Pooling CDFs" and max(w, key=w.get) == "Double Conformal")


def analyse(draws):
    rows = draws["rows"]
    r = len(rows)
    out = {"R": r, "n_trial": draws["n_trial"], "methods": {}}
    for m in METHODS:
        w = np.array([row["summary"][m]["width"] for row in rows])
        c = np.array([row["summary"][m]["coverage"] for row in rows])
        within_var = np.mean([row["summary"][m]["width_se"] ** 2 for row in rows])
        half = 1.96 * w.std(ddof=1) / math.sqrt(r)
        out["methods"][m] = {
            "width_mean": float(w.mean()), "width_ci95_half": float(half),
            "width_sd_between_observed": float(w.std(ddof=1)),
            "width_sd_between_corrected": float(math.sqrt(max(w.var(ddof=1) - within_var, 0.0))),
            "width_p025": float(np.quantile(w, 0.025)), "width_p975": float(np.quantile(w, 0.975)),
            "coverage_mean": float(c.mean()), "coverage_ci95_half": float(1.96 * c.std(ddof=1) / math.sqrt(r)),
            "verdict": classify(float(w.mean()), float(half), TABLE1_WIDTH[m], NOTEBOOK_WIDTH[m]),
        }
    hcp = out["methods"]["HCP"]
    out["primary"] = {"endpoint": "HCP mean width over R training draws", "value": hcp["width_mean"],
                      "ci95_half": hcp["width_ci95_half"], "verdict": hcp["verdict"]}
    out["mechanism_check"] = {
        "hcp_pooled_coverage_in_band": COVERAGE_BAND[0] <= hcp["coverage_mean"] <= COVERAGE_BAND[1],
        "hcp_width_between_sd_corrected_at_least_0.2": hcp["width_sd_between_corrected"] >= 0.2,
    }
    out["ordering_fraction"] = sum(ordering_holds(row["summary"]) for row in rows) / r
    return out


def main():
    with open(os.path.join(PKG, "results", "extension", "draws.json")) as f:
        draws = json.load(f)
    res = analyse(draws)
    with open_new(os.path.join(PKG, "results", "extension", "endpoint.json")) as f:
        json.dump(res, f, indent=1)
    print(json.dumps(res, indent=1))


if __name__ == "__main__":
    main()
