# Claims: study-017

Every sentence and number meant for the site or the email. Evidence pointers and display values are in claims.json under the same id.

| Id | Claim | Label | Evidence |
|---|---|---|---|
| C1 | Averaged over 42 independent training draws, HCP mean interval width is 4.7414 plus or minus 0.1070, within 0.25 of Table 1's 4.5582, and the interval excludes the released notebook's 5.4151. | clean rerun | results/extension/endpoint.json, results/extension-validation.json, results/rerun.json |
| C2 | The 95% interval runs from 4.6346 to 4.8481, so it also excludes 4.5582; the mean sits about 0.18 above Table 1. | separately implemented local validation | results/extension-validation.json |
| C3 | The released notebook, replayed at seed 1234 with one fit (intercept 0.353, slope 0.536), reproduced 16 of 16 saved numbers within 0.00005; its HCP width of 5.4151 is 0.86 above Table 1. | released-output replay | results/baseline/baseline.json, BASELINE_FIDELITY.md |
| C4 | The replay matches Table 1 coverage for 4 of 4 methods within 0.0038. | released-output replay | results/baseline/baseline.json |
| C5 | Pooling CDFs mean width is 3.7790 (Table 1 3.6016, notebook 4.3578) and Double Conformal is 5.4866 (Table 1 5.4658, notebook 5.7489); both are supported. | separately implemented local validation | results/extension-validation.json, BASELINE_FIDELITY.md |
| C6 | Subsampling Once is inconclusive: its mean width of 4.6031 is within 0.25 of both Table 1's 4.5645 and the notebook's 4.8216. | separately implemented local validation | results/extension-validation.json, BASELINE_FIDELITY.md |
| C7 | Pooled HCP coverage is 0.8549, inside Theorem 1's band of 0.80 to 0.982, and the corrected between-draw sd of HCP width is 0.327, above the 0.2 threshold. | separately implemented local validation | results/extension-validation.json |
| C8 | The full Table 1 ordering of coverage and width held in 40 of 42 draws. | separately implemented local validation | results/extension-validation.json |
| C9 | Per-draw HCP width ranges from 4.244 to 5.739 (2.5th to 97.5th percentile), so one training draw can land near either reference. | separately implemented local validation | results/extension-validation.json |
| C10 | A separate validator passed 17 of 17 checks and rejected 9 of 9 planted corruptions; a clean rerun compared 21691 numbers with 0 differences at 1e-9. | clean rerun | results/extension-validation.json, results/rerun.json |
| C11 | Claims cover K=20, N=2 only; the K=100, N=5 row of Table 1 is unrun. | unrun | PROTOCOL.md |

Notes beside the numbers:
- C7: the protocol did not fix the divisor for the within-draw variance. With n the value is 0.327; with n minus 1 it is 0.326. The 0.2 threshold holds under both.
- C8: 40 of 42 counts the clause "Pooling CDFs coverage below 0.8" from BASELINE_FIDELITY.md. Without it the count is 41 of 42.
- No claim contradicts the paper, so sensitive_finding is not set.
