# Protocol: does pixel intensity place Fashion-MNIST and USPS among the closest *NIST pairs under OTDD?

## Status at registration

UNRUN; locally frozen on 2026-12-02 by `prt seal`. Only the development slice (train splits) has been used. The evaluation cohort (test splits) has not been loaded for any distance computation.

## Question

In the Figure 4 setting of arXiv 2002.02923, does per-image standardization (zero mean, unit L2 norm) change the rank of the Fashion-MNIST and USPS pair among the 10 pairwise OTDD values?

## Hypothesis

The pair ranks low on raw pixels because both datasets have high mean intensity and wide frame coverage, which the Euclidean feature term rewards. Standardization removes that component, so the pair's rank should rise by 3 or more positions out of 10.

Development-slice result, stated before the seal so the reader can weigh it: on 2 train-split seeds the shift was +1 on both (rank 1 to rank 2), which is a tie under the rule below. The evaluation tests whether that holds on held-out test splits; it does not favor the hypothesis.

## Data

MNIST, EMNIST letters (26 classes), Fashion-MNIST, KMNIST, USPS (16 x 16 resized to 28 x 28), raw files from the original hosts, sha256 in `environment/data.sha256`. Pixels scaled to [0, 1] and normalized with mean 0.1307 and std 0.3081, as in otdd.

## Evaluation cohort

Test splits only (10000, 20800, 10000, 10000 and 2007 images). 1000 images per dataset per seed, drawn without replacement with `numpy.random.default_rng(seed)` (second dataset of a pair uses seed + 1). Seeds 100, 101 and 102, fixed now. The development slice used train splits with seeds 0 and 1.

## Methods

Official otdd code at commit 72f1b22 (MIT), `DatasetDistance` with `inner_ot_method='gaussian_approx'`, debiased Sinkhorn, p 2, entreg 0.1, lambda_x 1, spectral square root, CPU float32, plus the `symeig` shim described in FEASIBILITY.md. Each seed yields three 10-pair matrices: raw with lambda_y 1, raw with lambda_y 0, standardized with lambda_y 1.

Commands, run in this order through `prt heavy`:

```
.venv/bin/python src/run_pairs.py --split test --n 1000 --seeds 100 101 102 --lambda-y 1 0 --out eval-raw
.venv/bin/python src/run_pairs.py --split test --n 1000 --seeds 100 101 102 --lambda-y 1 --standardize --out eval-standardized
.venv/bin/python src/analyze.py results/eval-raw/progress.jsonl results/eval-standardized/progress.jsonl --out results/eval-summary.json
```

## Control

The raw-pixel matrix on the same seeds and the same subsamples, which is the paper's own setting. Both arms see identical images; only the per-image transform differs.

## Primary endpoint

Per-seed shift in the rank of Fashion-MNIST and USPS (rank 1 is the smallest of 10), standardized minus raw, at lambda_y 1. Target for support: mean shift of at least 3 with every seed at least 2.

## Analysis plan

- Independent unit: the seed (one fresh subsample of all five datasets). The 10 pairs within a seed share data and are not independent, so no pair-level test is run.
- Decision rule (`src/analyze.py`, `endpoint`): supports if mean shift is at least 3 and the minimum is at least 2; tie if the absolute mean shift is at most 1 (the equivalence margin); otherwise inconclusive.
- Discriminating power (development slice, 2 seeds): the raw rank of the pair was 1 on both seeds, with a gap of 69 and 73 to the next pair against a seed-to-seed change of 15 in that pair's value. Under standardization the rank was 2 on both seeds, with gaps of 0.02 to 0.06 to the neighbouring pairs against a seed-to-seed change of 0.02 in the pair's value (values rounded to 2 decimals). The target pair's rank did not move between seeds in either arm, so a shift of 2 or more positions is resolvable; the closeness to MNIST and EMNIST under standardization (gap 0.02 on seed 1) means rank 1 versus 2 is the least stable comparison. Minimum detectable effect: 1 rank position. With 0 rank variance on the development slice, 3 seeds is the smallest cohort that still allows a majority and a minimum check; a discordant-pair floor does not apply because the endpoint is a within-seed rank, not a paired binary outcome.
- No significance test: with 3 seeds the rule above is descriptive and is reported as such.
- Inconclusive: any mean shift strictly between 1 and 3, or a seed whose raw rank differs from the others by more than 3.

## Secondary measures

- Kendall tau between each raw matrix and Figure 4 (development: 0.867 on both seeds).
- Whether MNIST and EMNIST is the closest pair under standardization (development: yes on 2 of 2 seeds).
- Mechanism check: share of the raw OTDD carried by the feature term, the lambda_y 0 value divided by the lambda_y 1 value, for the target pair against the median of the other 9 pairs (development: 357 of 765 and 351 of 750 for the target).
- Wall time per matrix.

## Costs

About 2.5 minutes per lambda_y 1 matrix and 1 second per lambda_y 0 matrix on 4 CPU threads (development timing), so about 15 minutes for the full evaluation. No paid services.

## Rerun tolerance

A clean rerun with the same seeds must give identical ranks for all 10 pairs in every arm and values within 1 percent (float32 Sinkhorn and eigen decompositions may differ in the last digits across thread counts).

## Failure handling

The runner refuses to start if the seal does not match or the output directory exists. A failed run keeps its directory and log; the fix goes in `AMENDMENT-<n>.md` and a new output name. No result is deleted or overwritten.

## Validation scope

Covers the OTDD ranking of 10 *NIST pairs at 1000 samples per dataset, one entreg (0.1) and the Gaussian inner approximation. It does not cover other sample sizes, exact inner OT, other feature spaces, or the transfer-learning correlation of Figures 5 to 8.

## Unrun

- The evaluation runs above (both commands and the analysis).
- Exact inner OT (`inner_ot_method='exact'`) and the sample-size sweep.
- Any transfer-learning experiment.
