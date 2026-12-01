# Hierarchical conformal prediction: averaging Table 1 widths over training draws

An independent study of Lee, Barber and Willett, "Distribution-free inference with hierarchical data" (arXiv 2306.06342v4), Section 2.4, Table 1, setting K=20, N=2, alpha=0.2.

## Question
The released notebook fits the regression once and reports an HCP interval width of 5.4151, while Table 1 reports 4.5582. Does averaging over independent training draws bring the width back to Table 1?

## Finding
Over 42 of 42 training draws (seeds 20001 to 20042, 50 calibration trials each), the HCP mean interval width is 4.7414 plus or minus 0.1070 (95% interval 4.6346 to 4.8481). That is 0.183 above Table 1's 4.5582, inside the 0.25 equivalence margin fixed before the run, and the interval excludes the notebook's 5.4151. The verdict by the sealed protocol is supported. Limit: the interval also excludes 4.5582, so the verdict depends on the margin we chose.

Control: the released notebook replayed at seed 1234 gives HCP width 5.4151 (one fit, intercept 0.353, slope 0.536).

## What was done
- Reproduced (released-output replay): the notebook's 16 of 16 saved numbers within 0.00005, and Table 1 coverage for 4 of 4 methods within 0.0038. Table 1 widths were not reproduced by the replay (gaps 0.26 to 0.86).
- Extended and measured (actual local execution, then separately implemented local validation and a clean rerun): widths for 4 methods averaged over 42 draws. Pooled HCP coverage 0.8549; Pooling CDFs 3.7790 and Double Conformal 5.4866 supported; Subsampling Once 4.6031 inconclusive; full Table 1 ordering held in 40 of 42 draws.
- Application: a static page (website/) with a draw bench that steps through the 42 draws, a width ruler, a four-method table and a JSON export with provenance.

Full numbers and limits: FINDINGS.md. Every claim with its evidence pointer: CLAIMS.md and claims.json.

## Run it
Needs uv and Python 3.12. The scripts import `prt.integrity` from the research toolkit through a `sys.path.insert` line with a laptop path; change that line on another machine.

```
cd environment && uv sync --python 3.12
.venv/bin/python -m pytest -q ../tests          # 8 tests
cd ..
python3 -B validate/validate_extension.py --out /tmp/validation.json   # standard library only
python3 -B validate/compare_rerun.py            # refuses to run if results/rerun.json exists
```

Runners refuse to overwrite results. To rerun the extension, see the commands in PROTOCOL.md and HANDOFF.md.

Site:
```
cd website
npm ci
npm run build      # writes dist/
npm run check      # projection check against validated results
npm run preview    # serves on 127.0.0.1
```

## Evidence labels
released-output replay, actual local execution, separately implemented local validation, clean rerun, unrun. Each claim in claims.json carries one.

## Limits
- The 0.25 margin was our choice. The remaining 0.18 gap to Table 1 could come from a refit scheme, test set or seed policy in the authors' unreleased Table 1 run; this study cannot tell those apart.
- Novelty of the averaging-over-draws check was not searched.
- Unrun: the K=100, N=5 row of Table 1.

## Licenses and credits
Our code is MIT (LICENSE). src/hcp.py ports MIT code from the authors' repository at commit 8ac427c; see THIRD_PARTY_NOTICES.md and DATA_AND_LICENSES.md.

Built by Harsh Kashyap.

An independent study of "Distribution-free inference with hierarchical data"; not affiliated with or endorsed by its authors.
