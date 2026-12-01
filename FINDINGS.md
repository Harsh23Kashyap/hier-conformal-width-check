# Findings

Paper: Lee, Barber and Willett, "Distribution-free inference with hierarchical data", arXiv 2306.06342v4, Section 2.4, Table 1, K=20, N=2, alpha=0.2.

## Primary result
Averaged over 42 of 42 independent training draws (seeds 20001 to 20042, 50 calibration trials each, 2100 in total), HCP mean interval width is 4.7414 plus or minus 0.1070 (95% interval 4.6346 to 4.8481). Table 1 reports 4.5582. The mean is 0.183 above it, inside the 0.25 equivalence margin, and the interval excludes the released notebook's 5.4151. By the protocol rule the verdict is supported. The half-width of 0.1070 is below the 0.15 precision floor, so the result is not inconclusive.

The interval also excludes 4.5582. The mean falls inside the margin but is not centred on Table 1.

Labels: clean rerun, and separately implemented local validation.

## Control beside it
The released notebook, replayed at seed 1234, fits the regression once (intercept 0.353, slope 0.536). The replay reproduced 16 of 16 saved numbers within 0.00005 and matched Table 1 coverage for 4 of 4 methods within 0.0038. Its HCP width is 5.4151, 0.86 above Table 1. Label: released-output replay.

## Mechanism and secondary results
- Pooled HCP coverage is 0.8549, inside Theorem 1's band of 0.80 to 0.982.
- The corrected between-draw sd of HCP width is 0.327, above the 0.2 threshold. The protocol did not fix the divisor for the within-draw variance: with n the value is 0.327, with n minus 1 it is 0.326. The threshold holds under both.
- Pooling CDFs: 3.7790 (Table 1 3.6016, notebook 4.3578), supported.
- Double Conformal: 5.4866 (Table 1 5.4658, notebook 5.7489), supported.
- Subsampling Once: 4.6031, inconclusive, because it is within 0.25 of both Table 1's 4.5645 and the notebook's 4.8216.
- The full Table 1 ordering of coverage and width held in 40 of 42 draws. That count includes the clause "Pooling CDFs coverage below 0.8" from BASELINE_FIDELITY.md; without the clause it is 41 of 42.
- Per-draw HCP width runs from 4.244 to 5.739 (2.5th to 97.5th percentile), so a single training draw can land near either reference.

## Checks
A separate validator (standard library only, no import of the producer code) passed 17 of 17 checks and rejected 9 of 9 planted corruptions. The clean rerun from environment/uv.lock compared 21691 numbers across 4 methods, 42 draws and the seed 1234 control, and found 0 differences at 1e-9.

## What failed
The first baseline attempt crashed because a dict was passed where a list was needed. It wrote no results; its log is kept at results/baseline-run.log. The extension run, the analysis, the validation and the rerun all exited 0. No amendment was made.

## Limits
- The 0.25 margin was our choice. Because the 95% interval excludes 4.5582, the margin is what makes the verdict "supported". The remaining 0.18 could come from a different refit scheme, test set or seed policy in the authors' unreleased Table 1 run, and this study cannot tell those apart.
- The result agrees with Table 1 within the margin, so sensitive_finding is not set. The notebook's larger width comes from a difference in setup (one fit against an average over fits).
- Novelty of the averaging-over-draws check was not searched at quick depth.

## Unrun
- The K=100, N=5 row of Table 1 (not part of this protocol). Running it needs AMENDMENT-1.md first, since PROTOCOL.md is sealed.
