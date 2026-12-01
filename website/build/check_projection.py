"""Compare every field in dist/data.json back to claims.json and results/. Exit 1 on any difference."""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
from project_data import PKG, project  # noqa: E402

DIST = os.path.join(os.path.dirname(__file__), "..", "dist", "data.json")


def main():
    shipped = json.load(open(DIST))
    expected = project()
    claims = {c["id"]: c for c in json.load(open(os.path.join(PKG, "claims.json")))["claims"]}
    problems = []
    for c in shipped["claims"]:
        src = claims.get(c["id"])
        if not src:
            problems.append(f"claim {c['id']} not in claims.json")
        elif any(src[k] != c[k] for k in ("text", "label", "evidence", "display_values")):
            problems.append(f"claim {c['id']} differs from claims.json")
    for key in sorted(set(expected) | set(shipped)):
        if key == "claims":
            continue
        if expected.get(key) != shipped.get(key):
            problems.append(f"field {key} differs from a fresh projection of results/")
    for p in problems:
        print("FAIL", p)
    print("projection check", "FAIL" if problems else "PASS", f"({len(shipped['draws'])} draws, {len(shipped['claims'])} claims)")
    sys.exit(1 if problems else 0)


if __name__ == "__main__":
    main()
