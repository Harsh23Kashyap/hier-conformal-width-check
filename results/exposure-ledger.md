# Exposure ledger: study-017

What was seen before the seal, so the evaluation cohort stays unseen.

| Date | What ran | Seeds | Trials | Output | Seen by the designer |
|---|---|---|---|---|---|
| 2026-12-01 | Baseline replay of Simulation_1.ipynb, attempt 1 | 1234 | 0 (crashed before the first trial finished: list versus dict bug) | results/baseline-run.log | Traceback only |
| 2026-12-01 | Baseline replay, attempt 2 | 1234 | 500 | results/baseline/, results/baseline-run-2.log | All summaries |
| 2026-12-01 | Development slice for the discriminating-power check | 9001 to 9008 | 50 per seed, 400 total | results/dev/dev_slice.json, results/dev-slice.log | All summaries |
| 2026-12-01 | Sealed extension run (evaluation cohort), after the seal | 20001 to 20042 | 50 per seed, 2100 total | results/extension/, results/receipts/ | All summaries, after the run |

Evaluation seeds 20001 to 20042 had not been run when the protocol was sealed.
