# Environment setup

1. Install uv (0.11 or later) and git.
2. `cd environment && uv sync` creates `.venv` from `uv.lock` (Python 3.13, torch 2.12.1 CPU).
3. Clone the official code at the pinned commit:
   `git clone https://github.com/microsoft/otdd <cache>/repos/microsoft_otdd && git -C <cache>/repos/microsoft_otdd checkout 72f1b22d6c688e15db416194c9fe42262d927303`
4. Download the raw dataset files listed in FEASIBILITY.md into `<cache>/datasets/{mnist,emnist,fashion-mnist,kmnist,usps}` and check them with `shasum -a 256 -c data.sha256` from `<cache>/datasets`.
5. If the cache lives elsewhere, edit `CACHE` in `src/nist_data.py` and `OTDD_SRC` in `src/run_pairs.py` (both are sealed, so this needs an amendment).
6. Tests: `.venv/bin/python -m pytest -q ../tests`.
