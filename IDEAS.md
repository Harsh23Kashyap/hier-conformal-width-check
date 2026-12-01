# IDEAS: study-017

## Candidates
1. Training-draw variance of interval width. Redraw the training groups (and so the least-squares fit) across runs and test whether Table 1's widths match the average over draws, while the released notebook's widths match one unlucky draw. Cost: seconds. Directly addresses the notebook versus Table 1 gap.
2. K versus N at a fixed budget of K times N points. The Discussion names the study-design trade-off as open. Compare HCP width and coverage at (K, N) = (20, 10), (40, 5), (100, 2). Cost: minutes. Needs a design choice for K_0 and K_1 that the paper does not fix.
3. Empirical versus analytic coverage. Replace the normal-CDF coverage with the empirical indicator of equation (8) on fresh test responses and measure the change. Cost: seconds; expected change is only Monte Carlo noise, so low information.

## Novelty check
Not searched (quick depth). The closest paper met in the reading is Dunn, Wasserman and Ramdas (2022), the source of the three comparison methods, as cited in Section 2.3 of the paper. Candidate 1 is a reproduction check of one released table, not a claim of a new method.

## Chosen hypothesis
Candidate 1. Mechanism: HCP's threshold is a weighted quantile of |Y - muhat(X)| on calibration groups. A poor linear fit inflates the residuals, so it widens every method's intervals, while Theorem 1's coverage guarantee holds conditional on any fixed fit. The notebook's single fit (intercept 0.353, slope 0.536) is far from the best linear approximation (1.2, 1.0).

Prediction: averaged over 42 independent training draws (50 calibration trials each), the HCP mean width lands within 0.25 of Table 1's 4.5582 and more than 0.25 from the notebook's 5.4151, and pooled HCP coverage stays in [0.80, 0.982].

Outcomes that can be told apart:
- Supported: mean within 0.25 of 4.5582, 95% interval excludes 5.4151.
- Not supported (fixed-fit reading): mean within 0.25 of 5.4151 and not of 4.5582.
- Not supported (neither): mean more than 0.25 from both.
- Inconclusive: 95% interval half-width above 0.15.
