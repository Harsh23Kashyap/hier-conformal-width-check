# Environment for study-017

Needs uv (any recent version; 0.11.31 was used) and network access for the first install.

```
cd environment
uv sync --python 3.12          # installs numpy 1.26.1, scipy 1.11.3, pytest 8.3.3 from uv.lock
.venv/bin/python -m pytest -q ../tests
.venv/bin/python ../scripts/run_baseline.py   # refuses to run if results/baseline/ already holds output
```

uv downloads CPython 3.12 if it is missing. The scripts import `prt.integrity` from the toolkit at `<workspace>/toolkit`; on another machine, change the path in the `sys.path.insert` line of each script.
