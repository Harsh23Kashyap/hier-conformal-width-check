# validate

Written separately from the producer code; neither file imports src/hcp.py or scripts/.

- validate_extension.py: standard library only. Recomputes the endpoint from results/extension/draws.json, checks its sha256 against the analysis receipt, and runs 9 planted corruptions. Writes results/extension-validation.json, or the path after `--out`; refuses to overwrite.
- compare_rerun.py: compares results/rerun-1/ with the first outputs at a 1e-9 tolerance and writes results/rerun.json once.
