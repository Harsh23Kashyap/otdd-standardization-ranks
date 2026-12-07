# validate

- validate_eval.py: recomputes the endpoint from the raw progress.jsonl and done.json files only, checks the seal and data hashes, and rejects 10 planted corruptions. It imports nothing from src/ or scripts/. `--skip-data` drops the data hash check for copies without ../../cache/datasets.
- compare_rerun.py: compares the clean rerun with the first results and writes results/rerun.json (refuses to overwrite).
