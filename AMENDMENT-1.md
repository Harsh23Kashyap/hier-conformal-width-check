# Amendment 1: relative toolkit path in the run code

Date: 2026-12-01. Stage 5 correction, made after the audit (AUDIT.md) and the final verification found hard-coded home-directory paths in 6 of the release scripts.

## What changed

Path lookups only. No method, seed, cohort, endpoint, margin, threshold or analysis step changed.

- scripts/analyse_extension.py, scripts/run_extension.py (both sealed), scripts/dev_slice.py, scripts/rerun_clean.py and scripts/run_baseline.py: the `sys.path` line that finds the toolkit is now `os.path.join(os.path.dirname(os.path.dirname(PKG)), "toolkit")`, where PKG is the package folder computed from the file's own location. With the layout `<root>/projects/study-017` and `<root>/toolkit`, this resolves to the same folder as the old absolute path.
- validate/compare_rerun.py (not sealed): the commands it records are relative to the research root, and two optional arguments name the run directory and the output file, so a later comparison writes its own record and never touches results/rerun.json.

## What was kept

- The 6 original files and the original seal are kept byte for byte in private/amendment-1/original/ (private because they hold the home-directory path). The original seal is also kept as results/freeze-pre-amendment-1.json; its hashes for analyse_extension.py and run_extension.py match the copies.
- results/extension/, results/baseline/, results/dev/, results/rerun-1/, results/extension-validation.json and results/rerun.json are first outputs and are not edited. They were produced by the original code.

## New seal and checks

- results/freeze.json is a new seal (label `amendment-1`) over the same 7 files as before plus this file.
- Check run: the amended scripts/rerun_clean.py writes results/amendment-1/ under prt heavy with the locked venv, and validate/compare_rerun.py compares it with the first outputs into results/amendment-1-rerun.json (tolerance 1e-9, timings excluded). If it does not match, the non-match is reported and results/extension/ stays the result of record.
