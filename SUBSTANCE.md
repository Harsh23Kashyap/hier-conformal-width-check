# Substance: study-017

## What an expert learns
The released notebook fits the regression once, and that one fit (intercept 0.353, slope 0.536) inflates HCP width to 5.4151; averaged over 42 independent training draws the width is 4.7414 plus or minus 0.1070, within 0.25 of Table 1's 4.5582, while coverage matches Table 1 either way.

## Strongest objection
Averaging over draws does not land on Table 1: the 95% interval (4.6346 to 4.8481) excludes 4.5582, so the 0.25 margin, chosen by us, is what makes the verdict "supported". A different refit scheme, test set or seed policy in the authors' unreleased Table 1 run could explain the remaining 0.18, and this study cannot tell those apart.

## Auditor verdict
Accept (auditor, 2026-12-01). 11 of 11 claims trace to evidence and to the site text, and the objection above is stated on the site in C2. Not thin: the single-fit explanation for the notebook's 5.4151 is measured over 42 of 42 draws and confirmed by a clean rerun. Release is blocked separately by the privacy scan (AUDIT.md).
