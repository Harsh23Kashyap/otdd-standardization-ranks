# Standardization and the OTDD ranks of the *NIST datasets

An independent study of Geometric Dataset Distances via Optimal Transport (Alvarez-Melis and Fusi, arXiv 2002.02923, NeurIPS 2020), run with the authors' code, microsoft/otdd at commit 72f1b22 (MIT).

## Question

Figure 4 of the paper gives the optimal transport dataset distance (OTDD) for all 10 pairs of MNIST, EMNIST letters, Fashion-MNIST, KMNIST and USPS. Fashion-MNIST and USPS is the second closest pair there. Does per-image standardization (zero mean, unit L2 norm) change the rank of that pair? The question, the rule and the seeds were fixed in PROTOCOL.md and sealed before the evaluation ran.

## Finding

Verdict: tie under the pre-registered rule.

- On 3 of 3 seeds (100, 101, 102; test splits, 1000 images per dataset) the Fashion-MNIST and USPS pair moved from rank 1 to rank 2 of 10 under standardization, a shift of +1 each time.
- The support target was a mean shift of at least 3 with every seed at least 2. It was missed.
- Control, the raw-pixel matrix on the same subsamples: Fashion-MNIST and USPS was the closest pair on 3 of 3 seeds. Kendall tau against the 10 Figure 4 values was 0.778, 0.822 and 0.778.

## Reproduced, extended, measured

- Reproduced: the 5 x 5 OTDD matrix of Figure 4 with the code defaults (Gaussian inner approximation, entreg 0.1). The ranking agrees with Figure 4 at Kendall tau 0.867 on 2 of 2 development seeds, but our raw runs put Fashion-MNIST and USPS closest where Figure 4 puts MNIST and EMNIST closest, and all 10 development values sit 17 to 32 percent below Figure 4. The paper does not state the Figure 4 sample size or regularization, so we read this as a difference in setup. Details in BASELINE_FIDELITY.md and FINDINGS.md.
- Extended: the same matrix with per-image standardization, and a feature-term-only run (lambda_y 0) as a mechanism check.
- Application: the site in `website/` lets a reader pick any of the 10 pairs and a seed, compare its rank with another pair under both settings, and export the record it shows.

## How to run

1. Environment: see `environment/README.md` (uv, Python 3.13, torch 2.12.1 CPU, the otdd clone at the pinned commit, dataset hashes in `environment/data.sha256`).
2. Tests: `cd environment && .venv/bin/python -m pytest -q ../tests` (8 tests).
3. Evaluation (about 8 minutes per arm on a laptop CPU): the three commands in PROTOCOL.md, Methods.
4. Validator, from the package folder: `python3 validate/validate_eval.py --out "$(mktemp -d)/validation.json"`. It reads only the raw progress files. Add `--skip-data` when the datasets are not at `../../cache/datasets`; that drops only the dataset hash check (15 of 15 checks instead of 16 of 16).
5. Clean rerun: `python3 scripts/rerun_clean.py`, then `python3 validate/compare_rerun.py`.
6. Site: `cd website && npm ci && npm run build && npm run check`, then `npm run preview` (serves on 127.0.0.1).

## Evidence labels

- actual local execution: the baseline and both evaluation arms.
- separately implemented local validation: `validate/validate_eval.py`, 16 of 16 checks passed, 10 of 10 planted corruptions rejected.
- clean rerun: 90 of 90 values and 9 of 9 rank orders identical.
- locally frozen: PROTOCOL.md and the code it names (`results/freeze.json`).
- locally QA checked: the site, 41 of 41 checks.
- unrun: exact inner OT, a sample-size sweep, the transfer-learning experiments of Figures 5 to 8.
- awaiting deployment: the site has not been hosted.

## Limits

- 3 seeds, one sample size (1000), one entreg (0.1), the Gaussian inner approximation, CPU float32.
- The 10 pairs within a seed share data, so the rule is descriptive; no pair-level test was run.
- Under standardization the two closest pairs differ by 0.024, 0.009 and 0.005, so rank 1 against rank 2 is the least stable comparison here.
- Absolute OTDD values are not comparable with Figure 4; only ranks within our own runs are.

## Licenses and credits

Our code is under the MIT license (LICENSE). The otdd code is MIT, Copyright (c) Microsoft Corporation, and is used from an unmodified clone. Dataset licenses and what is redistributed: DATA_AND_LICENSES.md. Other notices: THIRD_PARTY_NOTICES.md.

This study was carried out with AI assistance. It is an independent study and is not affiliated with or endorsed by the paper's authors, Microsoft or Harvard University.

## Running the scripts from this repository

The scripts import one helper module, prt.integrity (file hashes and run receipts), which is included in vendor/prt/. Run them from the repository root with PYTHONPATH=vendor, for example `PYTHONPATH=vendor python3 -B scripts/<script>.py`. Where a command above sets PYTHONPATH=../../toolkit, use PYTHONPATH=vendor instead.
