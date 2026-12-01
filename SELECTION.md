# SELECTION: study-017

Depth: express (Harsh, 1 Dec: at most 2 candidates, take the first that passes the gate). Checked 2026-12-01. The pre-screen path tracker/eligibility/rebecca-willett-uchicago.json does not exist; tracker/screen/rebecca-willett-uchicago.json lists candidate papers and was used as a pointer only. Harsh's records show no paper named or offered by the professor.

## Candidate 1: Distribution-free inference with hierarchical data (chosen)
- Venue and year: arXiv 2306.06342, version 4 dated 2 Aug 2025 (PDF stamp). The screen file lists ACM Journal of Data Science, DOI 10.1145/3786352; not verified here.
- Authors, verified from the arXiv source (arxiv.tex line 60): Yonghoon Lee (Department of Statistics, University of Pennsylvania), Rina Foygel Barber (Department of Statistics, University of Chicago), Rebecca Willett (Department of Statistics and Department of Computer Science, University of Chicago). Willett is author 3 of 3.
- Open-access URL: https://arxiv.org/abs/2306.06342
- Code: https://github.com/rebeccawillett/Distribution-free-inference-with-hierarchical-data, commit 8ac427c2ad59fb2073e018bd41a73bcedbc9162b (9 May 2024), linked from the paper's footnotes. LICENSE file read: MIT License, "Copyright (c) 2023 Anonymous".
- Data: the reproduced result (Section 2.4, Figure 1, Table 1) uses synthetic data generated inside Simulation_1.ipynb. No external dataset, so no data license applies.
- Feasibility gate:
  - Authorship: pass (above).
  - Access: pass. arXiv PDF and source bundle are on disk in cache/study-017.
  - Artifact: pass. One Jupyter notebook using numpy, scipy, pandas and matplotlib, all pip-installable. The repo's req.tex is a conda export for osx-arm64 (numpy 1.26.1, scipy 1.11.3, matplotlib 3.8.0); pip pins can follow it.
  - Data: pass. Synthetic, seeded with np.random.seed(1234) and random.seed(1234).
  - Compute fit: pass on reading, unrun. 500 trials times 1000 test points times 4 methods in a Python loop, with 20 calibration scores per trial. Expected well under 30 minutes on CPU; not timed.
  - Scale: pass. The paper's smallest setting (K=20 groups, N=2) already shows the effect: against a 0.80 target, Pooling CDFs covers 0.7620, Double Conformal 0.8937, HCP 0.8562 (Table 1).
- Substance scores (judgment, not measured): scientific value 22/30, centrality 18/25, headroom 14/20, scale invariance 14/15, application and fit 7/10; total 75/100.
  - Centrality: Willett is last author on a methods paper with a UChicago statistics colleague; it is not her group's main deep-learning line.
  - Headroom: the Discussion names the K versus N study-design trade-off as open. The notebook covers only K=20, N=2, so the K=100, N=5 row is a direct extension.
  - Fit: matches the workbook area "Calibrated ML for scientific data".
- Known issue for the baseline: the notebook's saved output gives HCP coverage 0.8553 and width 5.4151; the paper's Table 1 gives 0.8562 and 4.5582. Mean coverage agrees to within 0.004 for all 4 of 4 methods, but every notebook width is larger, by 0.26 (Subsampling Once) to 0.86 (HCP). Open question, not explained yet.

## Candidate 2: Sketch-Augmented Features Improve Learning Long-Range Dependencies in Graph Neural Networks (not evaluated)
- Source: Harsh's workbook, DOI https://doi.org/10.52202/085713-2568 (NeurIPS 2025 per the workbook).
- Not checked: authorship, license, code and compute were not examined because candidate 1 passed the gate first, per the express rule.

## Chosen paper
Winner: candidate 1, "Distribution-free inference with hierarchical data", reproducing Section 2.4 (Figure 1 top row and Table 1, setting K=20, N=2, alpha=0.2). It passed every feasibility gate on reading, with pip-only code, synthetic data and an expected CPU run under 30 minutes. Candidate 2 was not needed.
