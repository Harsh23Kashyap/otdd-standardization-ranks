# Amendment 1: interpreter path for the evaluation commands

Written 2026-12-02, before any evaluation command ran. PROTOCOL.md is not edited.

PROTOCOL.md Methods writes the interpreter as `.venv/bin/python` and runs `src/run_pairs.py` from the package root. The virtual environment that `environment/README.md` creates lives at `environment/.venv`, so from the package root the interpreter is `environment/.venv/bin/python`. No `.venv` exists at the package root.

The evaluation therefore runs the three Methods commands unchanged except for that path, from the package root, through `scripts/run_extension.py`. That driver checks the seal, runs each command with one gzip receipt in `results/receipts/`, and logs start and end of each step to `results/extension-progress.jsonl`. Arguments, seeds, sample size, output names and sealed code are unchanged.
