# PROTOCOL: study-017

## Status at registration
UNRUN; locally frozen on 2026-12-01 by `prt seal`. The baseline replay (seed 1234) and a development slice (seeds 9001 to 9008) ran before the seal; see results/exposure-ledger.md. No evaluation seed has been run.

## Question
Table 1 of arXiv 2306.06342v4 (K=20, N=2) and the released Simulation_1.ipynb agree on coverage for 4 of 4 methods but disagree on width by 0.26 to 0.86. The notebook fits muhat once. Are Table 1's widths consistent with averaging over independent training draws?

## Hypothesis
Interval width depends on the fitted line, and the notebook's one fit (intercept 0.353, slope 0.536) is a poor draw. Averaged over independent training draws, HCP mean width lands within 0.25 of Table 1's 4.5582 and more than 0.25 from the notebook's 5.4151. Coverage does not depend on the fit, because Theorem 1 holds conditional on any fixed muhat.

## Data
Synthetic, from the paper's Section 2.4 model: per group alpha_k, beta_k iid N(0, 1); X_{k,i} = alpha_k + N(0, 1); Y_{k,i} = beta_k + mu(X_{k,i}) + N(0, 1), mu(x) = 1 + x + 0.1 x^2. Drawn as in the notebook with covariance ones + identity. K_0 = K_1 = 10, N = 2, alpha = 0.2, 1000 test points with X ~ N(0, 2).

## Evaluation cohort
- Unit: one training draw, which is one RandomState seed. The seed fixes the training groups, the least-squares fit, the 1000 test points and then 50 calibration trials, in the notebook's draw order (src/hcp.py notebook_replay).
- Cohort: seeds 20001 to 20042, R = 42 draws, 2100 calibration trials in total. Fixed now; no seed is added or dropped after the run.
- Development slice used before the seal: seeds 9001 to 9008 (8 draws by 50 trials) and the baseline seed 1234. None is part of the cohort.

## Methods
HCP, Pooling CDFs, Double Conformal and Subsampling Once, as ported from the notebook (src/hcp.py, MIT). Coverage is the analytic N(mu(x), 2) probability per test point, as in the notebook, averaged over the 1000 test points per trial. Width is the interval length averaged the same way. scripts/run_extension.py runs the cohort; scripts/analyse_extension.py computes every number below.

## Control
The released fixed-fit design: the notebook replay at seed 1234 (results/baseline/baseline.json), which matched the saved output on 16 of 16 numbers. It uses the same code, model, sample sizes and alpha; only the training draw differs. Table 1 is the second reference.

## Primary endpoint
HCP mean width over the 42 draws (mean of per-draw mean widths) with a 95% interval, mean plus or minus 1.96 times the between-draw sd over sqrt(42).
- Supported: within 0.25 of 4.5582, and the 95% interval excludes 5.4151.
- Not supported, fixed-fit reading: within 0.25 of 5.4151 and not within 0.25 of 4.5582.
- Not supported, neither: more than 0.25 from both.
- Inconclusive: 95% half-width above 0.15, or any case not listed above.

## Analysis plan
- Independent unit: the training draw. The 50 trials inside a draw share one fit and one test set, so they are clustered; per-draw means are the analysis values and the trial-level standard errors are not used for the endpoint.
- Discriminating-power check (development slice, 8 draws by 50 trials): observed between-draw sd of HCP mean width 0.362; mean within-draw se 0.138. The upper 80% confidence bound on the sd, with 7 degrees of freedom (chi-square 20th percentile 3.82), is 0.362 times sqrt(7/3.82) = 0.49. For a 95% half-width at most 0.15: R at least (1.96 times 0.4903 / 0.15)^2 = 41.04, so R = 42. R = 42 is the smallest cohort that clears this floor under the bound. The gap between the two references is 0.86, so a half-width of 0.15 resolves which one the mean sits near.
- The paper's ordering at this cohort: on the slice, the smallest coverage gap between adjacent methods is 0.032 (HCP versus Subsampling Once) and the per-method pooled coverage se over 2100 trials is about 0.0114 times sqrt(50/2100) = 0.0018, so each gap is above 10 se. Width gaps for the two ordering checks are at least 0.8 against a between-draw se of about 0.36/sqrt(42) = 0.056. The design can show the ordering. No design change was needed.
- Equivalence margin for agreement with a reference: 0.25 in width, about 0.6 between-draw sd and 29% of the 0.86 gap.
- Discordant-pair floor: not applicable; there are no paired binary outcomes.
- Mechanism check (one): pooled HCP coverage over the cohort lies in Theorem 1's band [0.80, 0.80 + 2/11 = 0.982], and the between-draw sd of HCP width, after subtracting the mean within-draw variance, is at least 0.2. If coverage leaves the band, the conditional-on-fit reading is wrong and the primary result is reported without the mechanism claim.
- Seeds: listed above; seed 1234 replay and the 8 development seeds stay outside the cohort.
- Inconclusive: as defined under Primary endpoint.

## Secondary measures
- The same mean, interval and verdict for Pooling CDFs, Double Conformal and Subsampling Once widths against their Table 1 and notebook values.
- Pooled coverage per method with 95% intervals.
- Fraction of the 42 draws in which the full Table 1 ordering (coverage and width) holds.
- 2.5th and 97.5th percentiles of per-draw HCP width, and where 4.5582 and 5.4151 fall in that range.

## Costs
CPU only, one process. The 500-trial baseline took 1.11 seconds; 2100 trials are expected to take under 10 seconds (not yet measured). Run through `prt heavy`. No network, no credentials, no GPU.

## Rerun tolerance
A clean rerun in a fresh venv from environment/uv.lock with the same seeds must reproduce every per-draw summary within 1e-9 absolute. numpy's legacy RandomState is deterministic for fixed seeds and versions; any difference is a non-match and is reported, not retried.

## Failure handling
- If the runner fails, the log and any partial progress.jsonl are kept; a fix goes in AMENDMENT-1.md with a new run directory. results/extension/ is never overwritten.
- If a sealed file changes, the runner refuses to start; that requires an amendment and a new seal.
- A result outside the stated outcomes is reported as inconclusive with the numbers.

## Validation scope
The endpoint is recomputed by a separate validator from results/extension/draws.json, reading per-trial values and not importing src/hcp.py or scripts/analyse_extension.py. The result says whether Table 1's widths are consistent with averaging over training draws in this port. It cannot show how the authors produced Table 1, since no Table 1 run log is released. Claims cover K=20, N=2 only.

## Unrun
- The extension itself: `cd <workspace>/toolkit && python3 -m prt heavy -- ./environment/.venv/bin/python ./scripts/run_extension.py`, then `./environment/.venv/bin/python ./scripts/analyse_extension.py`.
- The independent validator and the clean rerun.
- K=100, N=5 (Table 1 second row): not part of this protocol.
