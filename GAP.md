# GAP: study-017

Paper: Lee, Barber, Willett, "Distribution-free inference with hierarchical data", arXiv 2306.06342v4. Quick depth.

## Demonstrated
- Theorem 1: HCP covers a test point from a new group with probability at least 1 - alpha, and at most 1 - alpha + 2/(K_1 + 1) when scores are distinct, under hierarchical exchangeability (groups exchangeable, points exchangeable within a group given its size).
- Proposition 1: Pooling CDFs equals HCP run at alpha + (1 - alpha)/(K_1 + 1), so it can undercover when K_1 is small.
- Section 2.4 simulation (synthetic random-effects data, mu(x) = 1 + x + 0.1 x^2, a linear least-squares fit, alpha = 0.2, 500 trials, 1000 test points): at K=20, N=2, Table 1 reports coverage 0.8562 for HCP, 0.7620 for Pooling CDFs, 0.8937 for Double Conformal and 0.8151 for Subsampling Once, with widths 4.5582, 3.6016, 5.4658 and 4.5645.

## Reproducible here
- The released notebook at commit 8ac427c runs only K=20, N=2. Our port replays its saved output: 16 of 16 printed numbers within 0.00005 (BASELINE_FIDELITY.md), in 1.11 seconds.
- Coverage matches Table 1 within 0.004 for 4 of 4 methods. Widths do not: the notebook is wider for 4 of 4 methods, by 0.26 to 0.86.

## Weakness
- The notebook fits the least-squares model once, before the 500-trial loop, from seed 1234. Its fitted line is intercept 0.353, slope 0.536 (results/baseline/baseline.json). The best linear approximation to mu(x) under X ~ N(0, 2) has intercept 1.2 and slope 1.0. Every width in the notebook therefore depends on one training draw, and the reported standard errors (500 calibration draws) do not include training-draw variation.
- The paper text says muhat is fit on the training groups. It does not say whether the training groups are redrawn per trial, so the reader cannot tell which estimand Table 1's widths refer to.
- Coverage is computed analytically from the normal CDF, not by the empirical indicator in equation (8). This is exact for the model but is a different estimator from the one the paper defines.

## Prior work
- The paper itself compares against Dunn et al. (2022) methods (Pooling CDFs, Double Conformal, Subsampling Once). Section 2.3 calls a direct comparison "not entirely appropriate" because the assumptions differ.
- No search for later work was done at quick depth. Nothing here claims the training-draw question is new; it is a check of how one released table was produced.

## Outcomes
- Useful: a sealed run shows whether the Table 1 widths are consistent with averaging over training draws (redrawn fit), while coverage stays in Theorem 1's band for every draw. That would explain the notebook versus Table 1 gap without a code error.
- Tie or inconclusive: the 95% interval for the redrawn-fit mean HCP width is wider than 0.15 on each side, or sits within 0.25 of both references.
- Failure of the explanation: the redrawn-fit mean HCP width sits within 0.25 of the notebook's 5.4151, or more than 0.25 from both references. Then Table 1 came from something other than a training redraw, and that is reported as open.
