# BASELINE_FIDELITY: study-017

Written 2026-12-01 before the baseline ran. The Verdict section was appended after the run.

## Reported
Two reported references exist for the same setting (Section 2.4, K=20 groups, N=2 points per group, K_0=K_1=10, alpha=0.2, 500 trials, 1000 test points):

| Method | Table 1 coverage (se) | Table 1 width (se) | Released notebook coverage (se) | Released notebook width (se) |
|---|---|---|---|---|
| HCP | 0.8562 (0.0037) | 4.5582 (0.0453) | 0.8553 (0.0034) | 5.4151 (0.0488) |
| Pooling CDFs | 0.7620 (0.0045) | 3.6016 (0.0348) | 0.7658 (0.0042) | 4.3578 (0.0429) |
| Double Conformal | 0.8937 (0.0032) | 5.4658 (0.0538) | 0.894 (0.0031) | 5.7489 (0.0527) |
| Subsampling Once | 0.8151 (0.0051) | 4.5645 (0.0572) | 0.8177 (0.0048) | 4.8216 (0.0564) |

Table 1 is from the arXiv source, lines 529 to 548. The notebook values are the saved cell 16 output of Simulation_1.ipynb at commit 8ac427c.

Baseline target: the released notebook output. The authors release the code and its saved output, so the baseline is a released-output replay: our port must reproduce the saved numbers from the same seed. Table 1 is a secondary reference because the notebook widths already differ from it for 4 of 4 methods.

## Ours
- Code: src/hcp.py, a port of the notebook's four interval functions and weighted quantile (MIT). The 1000-point inner loop is vectorised; it draws no random numbers, so the random stream is unchanged.
- Random stream: np.random.RandomState(1234) in place of np.random.seed(1234). Both use the legacy Mersenne Twister, so the draws match. The notebook's random.seed(1234) feeds nothing and is dropped.
- Environment: Python 3.12.13, numpy 1.26.1, scipy 1.11.3 (the notebook's conda export lists numpy 1.26.1 and scipy 1.11.3 on osx-arm64, Python version not checked).
- Scale: the full 500 trials, not a slice. A slice cannot be compared with the released numbers, which are only printed as 500-trial aggregates, and the vectorised run takes seconds.
- No retraining beyond the notebook's single least-squares fit.

## Tolerance
Stated before the run:
- Against the released notebook output: every one of the 16 numbers (4 methods by coverage, coverage se, width, width se) within 0.0006 of the printed 4-decimal value. That allows 0.00005 rounding plus small differences from LAPACK in multivariate_normal's SVD. Any number outside this fails the replay.
- Against Table 1: coverage within 0.01 for each method (about 2 to 3 reported standard errors). Widths are not expected to match Table 1, given the known 0.26 to 0.86 gap; that gap is reported, not counted as a failure.
- Ordering, required in both: coverage Double Conformal > HCP > Subsampling Once > Pooling CDFs, and Pooling CDFs coverage below 0.8; width smallest for Pooling CDFs and largest for Double Conformal.

## Verdict
Within tolerance. Label: released-output replay.

- Released notebook output: 16 of 16 numbers within 0.00005 of the printed values (largest difference 0.0000497, Double Conformal); tolerance was 0.0006. Our values: HCP 0.8553, 0.0034, 5.4151, 0.0488; Pooling CDFs 0.7658, 0.0042, 4.3578, 0.0429; Double Conformal 0.8940, 0.0031, 5.7489, 0.0527; Subsampling Once 0.8177, 0.0048, 4.8216, 0.0564.
- Table 1 coverage: 4 of 4 within 0.01 (largest difference 0.0038, Pooling CDFs).
- Ordering: coverage Double Conformal > HCP > Subsampling Once > Pooling CDFs, Pooling CDFs below 0.8; width smallest for Pooling CDFs, largest for Double Conformal. Both hold.
- Table 1 widths: not reproduced, as expected before the run. Ours exceed Table 1 by 0.86 (HCP), 0.76 (Pooling CDFs), 0.28 (Double Conformal) and 0.26 (Subsampling Once). The notebook's single fit is intercept 0.353, slope 0.536. This gap is the subject of PROTOCOL.md.
- Run: 1.11 seconds, Python 3.12.13, numpy 1.26.1, scipy 1.11.3. Output in results/baseline/baseline.json and per_trial.json; log in results/baseline-run-2.log. The first attempt crashed (a dict passed where a list was needed) and its log is kept at results/baseline-run.log; it wrote no results.
