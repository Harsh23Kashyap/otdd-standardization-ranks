# Findings

Paper: Geometric Dataset Distances via Optimal Transport (Alvarez-Melis and Fusi, arXiv 2002.02923, NeurIPS 2020). Code: microsoft/otdd at commit 72f1b22 (MIT). Question, fixed in PROTOCOL.md before the evaluation ran: does per-image standardization (zero mean, unit L2 norm) change the rank of the Fashion-MNIST and USPS pair among the 10 pairwise OTDD values of Figure 4?

## Primary result

Verdict: tie under the pre-registered rule (actual local execution, separately implemented local validation, clean rerun).

- On 3 of 3 seeds (100, 101, 102; test splits, 1000 images per dataset) the Fashion-MNIST and USPS pair moved from rank 1 to rank 2 of 10 under standardization. The shift was +1 on each seed, mean 1.0.
- The support target was a mean shift of at least 3 with every seed at least 2. It was missed. A mean shift of at most 1 counts as a tie.
- The hypothesis was that raw pixel intensity explains why the pair ranks low. This evaluation does not support it: the pair stays among the 2 closest of 10 after standardization.

## Control

The control is the raw-pixel matrix on the same seeds and the same subsamples, which is the paper's own setting.

- Raw, lambda_y 1: Fashion-MNIST and USPS was the closest pair on 3 of 3 seeds (OTDD 758, 750, 737). MNIST and EMNIST was second on 3 of 3 seeds.
- Kendall tau of the raw matrix against the 10 Figure 4 values: 0.778, 0.822, 0.778. On the train-split development slice it was 0.867 on 2 of 2 seeds.
- Standardized, lambda_y 1: MNIST and EMNIST was the closest pair on 3 of 3 seeds. Kendall tau against Figure 4 fell to 0.378, 0.289, 0.244.

## Mechanism check

- Feature term only (lambda_y 0), raw: the target pair's OTDD was 354, 350, 344, and it was the smallest of 10 on 3 of 3 seeds.
- The feature term carries 0.467 of the target pair's raw OTDD on each seed, against a median of 0.497 to 0.499 for the other 9 pairs. The pair's closeness comes slightly more from the label term than for a typical pair, which argues against a pixel-intensity explanation.

## Difference from the paper

Figure 4 puts MNIST and EMNIST closest (1.04 x 10^3) and Fashion-MNIST and USPS second (1.10 x 10^3). Our raw runs swap these two on 3 of 3 evaluation seeds and 2 of 2 development seeds. All 10 of our development values sit 17 to 32 percent below Figure 4. The paper does not state the Figure 4 sample size or entropic regularization; we used 1000 images, entreg 0.1, the Gaussian inner approximation and our own USPS resize. We read the swap as a difference in setup, not as an error in the paper.

## What failed

- The first development run failed on `Tensor.symeig`, which current torch has removed. A shim was added and the failed run is kept in `results/dev-baseline-seed0-failed-symeig/`.
- The baseline scale check failed: MNIST to USPS averaged 885 over 2 development seeds, below the 945 to 1575 band set before the run.
- The protocol wrote the interpreter as `.venv/bin/python`; the environment lives at `environment/.venv`. AMENDMENT-1.md records the path change, written before any evaluation command ran.

## Checks

- Validator (`validate/validate_eval.py`, reads only raw progress files): 16 of 16 checks passed, 10 of 10 planted corruptions rejected.
- Clean rerun: 90 of 90 values and 9 of 9 rank orders identical, maximum relative difference 0.0.

## Limits

- 3 seeds, one sample size (1000), one entreg (0.1), the Gaussian inner approximation, CPU float32.
- The 10 pairs within a seed share data, so no pair-level test was run and the rule is descriptive.
- Under standardization the gap between the two closest pairs was 0.024, 0.009 and 0.005 on the 3 seeds (from the unrounded values in `results/eval-standardized/progress.jsonl`), so rank 1 versus rank 2 is the least stable comparison in the study.
- Absolute OTDD values are not comparable with Figure 4; only ranks within our own runs are.

## Unrun

- Exact inner OT (`inner_ot_method='exact'`).
- A sample-size sweep (the Figure 9 setting).
- Any transfer-learning experiment (Figures 5 to 8).
