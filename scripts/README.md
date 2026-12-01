# scripts

- run_baseline.py: replays Simulation_1.ipynb at seed 1234, 500 trials; writes results/baseline/.
- dev_slice.py: development slice, seeds 9001 to 9008, 50 trials each, run before the seal; writes results/dev/.
- run_extension.py: the sealed extension, seeds 20001 to 20042, 50 trials each; checks the seal first; writes results/extension/draws.json and progress.jsonl.
- analyse_extension.py: computes the endpoint from draws.json; writes results/extension/endpoint.json.
- rerun_clean.py: the clean rerun into a new folder given as its argument.

Each script refuses to overwrite existing output and imports prt.integrity from the toolkit folder two levels above the package (`<root>/toolkit` beside `<root>/projects/study-017`); AMENDMENT-1.md records the change from an absolute path.
