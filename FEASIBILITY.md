# FEASIBILITY: study-017

Checked 2026-12-01 on Harsh's laptop (macOS, Apple silicon).

## Tools
- uv 0.11.31 (Homebrew), CPython 3.12.13 from uv's managed interpreters.
- numpy 1.26.1 and scipy 1.11.3, matching the pins in the repo's req.tex conda export. pytest 8.3.3.
- Lockfile: environment/uv.lock, sha256 d4043b6a32aa09c3bac00eaf71c5620f3e3a03aa7a2cdf006e0848e10528c18b.

## Install commands used
```
cd environment
uv lock --python 3.12
uv sync --python 3.12
```
Both finished with exit code 0; uv resolved 8 packages. pandas and matplotlib from the notebook are not installed: the port needs neither (no table frame, no plot).

## Pinned inputs
- Simulation_1.ipynb at commit 8ac427c2ad59fb2073e018bd41a73bcedbc9162b, sha256 58a86749d7d6cc3a957e8463f652350f6c8ddfcfa22fce6a6d53ae385afd98f8 (cache/study-017/hier). Read in full; not executed. Its functions are ported to src/hcp.py under the MIT notice (src/LICENSE-upstream.txt).
- Paper PDF arXiv v4, sha256 2677aec2ba45c43425391afab76f21c244547705e2d2476229541394733edb78.
- Data: synthetic, generated in code. No download.

## Preflight
- `environment/.venv/bin/python -m pytest -q tests`: 8 passed in 1.95 seconds.
- Baseline replay, 500 trials: 1.11 seconds wall time (results/baseline/baseline.json), through `prt heavy`.
- Development slice, 8 training draws by 50 trials: finished in seconds (not timed separately).
- Disk: under 100 MB for the venv; results are JSON under 5 MB.
