"""Write public/data.json from validated results only. Fails if a validation did not pass or its input hash changed."""
import hashlib
import json
import os

PKG = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
OUT = os.path.join(os.path.dirname(__file__), "..", "public", "data.json")
METHODS = ["HCP", "Pooling CDFs", "Double Conformal", "Subsampling Once"]

# Reference and summary widths shown on the page, each read from one claim's display_values by position.
REFERENCES = {
    "table1": {"HCP": ("C1", 4), "Pooling CDFs": ("C5", 1), "Double Conformal": ("C5", 4), "Subsampling Once": ("C6", 2)},
    "notebook": {"HCP": ("C1", 5), "Pooling CDFs": ("C5", 2), "Double Conformal": ("C5", 5), "Subsampling Once": ("C6", 3)},
    "ours": {"HCP": ("C1", 1), "Pooling CDFs": ("C5", 0), "Double Conformal": ("C5", 3), "Subsampling Once": ("C6", 0)},
}
BAND = {"low": ("C2", 1), "high": ("C2", 2)}


def sha256(path):
    return hashlib.sha256(open(path, "rb").read()).hexdigest()


def per_draw(draws_path):
    raw = json.load(open(draws_path))
    rows = []
    for row in raw["rows"]:
        n = len(row["trials"])
        methods = {}
        for m in METHODS:
            methods[m] = {"coverage": sum(t[m][0] for t in row["trials"]) / n, "width": sum(t[m][1] for t in row["trials"]) / n}
        rows.append({"seed": row["seed"], "intercept": row["beta"][0], "slope": row["beta"][1], "n_trials": n, "methods": methods})
    return rows


def lookup(claims, ref):
    cid, idx = ref
    return claims[cid]["display_values"][idx]


def project(pkg=PKG):
    validations = [f for f in os.listdir(os.path.join(pkg, "results")) if f.endswith("-validation.json")]
    assert validations, "no validation results"
    for name in validations:
        rec = json.load(open(os.path.join(pkg, "results", name)))
        assert rec["passed"] is True, f"{name} did not pass"
        for rel, digest in rec["inputs"].items():
            assert sha256(os.path.join(pkg, rel)) == digest, f"{rel} changed after {name}"
    draws_rel = "results/extension/draws.json"
    claims_list = json.load(open(os.path.join(pkg, "claims.json")))["claims"]
    claims = {c["id"]: c for c in claims_list}
    data = {
        "schema": 1,
        "package_version": "1.0.0",
        "claims": [{k: c[k] for k in ("id", "text", "label", "evidence", "display_values")} for c in claims_list],
        "draws_source": {"path": draws_rel, "sha256": sha256(os.path.join(pkg, draws_rel))},
        "methods": METHODS,
        "draws": per_draw(os.path.join(pkg, draws_rel)),
        "references": {k: {m: lookup(claims, r) for m, r in v.items()} for k, v in REFERENCES.items()},
        "band": {k: lookup(claims, r) for k, r in BAND.items()},
    }
    body = json.dumps(data, sort_keys=True)
    data["data_sha256"] = hashlib.sha256(body.encode()).hexdigest()
    return data


def main():
    data = project()
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w") as f:
        json.dump(data, f, indent=1)
    print("wrote", os.path.relpath(OUT, PKG), len(data["draws"]), "draws")


if __name__ == "__main__":
    main()
