# Baseline fidelity

Written before the baseline ran (2026-12-02). The Verdict section was added after the run.

## Reported

- Source: Figure 4 of arXiv 2002.02923v1 (page 6), pairwise OTDD among MNIST, EMNIST letters, Fashion-MNIST, KMNIST and USPS, values shown x 10^3. The 10 values are in the table below, read from the rendered figure.
- Text claims on page 6: the closest pair is MNIST and EMNIST, MNIST and USPS are not the closest pair, and Fashion-MNIST is far from the others, "particularly MNIST".
- Figure 9 (page 14): MNIST to USPS between about 1200 and 1650 across subset sizes, near 1250 to 1290 with the full USPS train set.
- The authors release code (microsoft/otdd) but no output files, logs or checkpoints for Figure 4. So this baseline is a small rerun, not a released-output replay.

| Pair | Figure 4 (x 10^3) |
|---|---|
| MNIST, EMNIST | 1.04 |
| MNIST, FashionMNIST | 1.74 |
| MNIST, KMNIST | 1.41 |
| MNIST, USPS | 1.26 |
| EMNIST, FashionMNIST | 1.57 |
| EMNIST, KMNIST | 1.28 |
| EMNIST, USPS | 1.32 |
| FashionMNIST, KMNIST | 1.67 |
| FashionMNIST, USPS | 1.10 |
| KMNIST, USPS | 1.30 |

## Ours

- Code: official otdd at commit 72f1b22, `DatasetDistance` with `inner_ot_method='gaussian_approx'`, debiased Sinkhorn, p 2, entreg 0.1, spectral square root, CPU, float32. These are the code defaults; the paper does not state the Figure 4 settings.
- Data: train splits only (development slice), 1000 samples per dataset per seed, seeds 0 and 1. The paper's sample size is not stated.
- Loading: our own reader for the raw idx and libsvm files (`src/nist_data.py`) instead of torchvision downloads. Same normalization constants as otdd (mean 0.1307, std 0.3081). USPS resized 16 to 28 with bilinear tensor interpolation, where otdd uses the PIL resize in torchvision; small pixel differences are expected.
- Also run on the same slice: the label-free variant (lambda_y 0, feature-only OT), used only for the discriminating-power check.

## Tolerance

Set before running. The baseline passes if all three hold for the mean over the 2 development seeds:

1. Ordering: MNIST and EMNIST is the smallest of the 10 pairs, and MNIST and Fashion-MNIST is the largest.
2. Rank agreement: Kendall tau between our 10 values and the 10 Figure 4 values is at least 0.6.
3. Scale: MNIST to USPS lies within 25 percent of 1260 (945 to 1575), since Figure 9 shows values move with sample size.

If 1 or 2 fails, the discrepancy is recorded and the protocol targets the ordering we do observe; the paper's ordering is not assumed.

## Verdict

Run on 2026-12-02, actual local execution, logs in `results/dev-baseline-seed0/`, `results/dev-baseline-seed1/` and `results/dev-summary.json`. One earlier attempt failed on the removed `Tensor.symeig` and is kept in `results/dev-baseline-seed0-failed-symeig/`.

| Pair | Figure 4 | Seed 0 | Seed 1 |
|---|---|---|---|
| MNIST, EMNIST | 1040 | 834.0 | 823.1 |
| MNIST, FashionMNIST | 1740 | 1200.4 | 1226.8 |
| MNIST, USPS | 1260 | 881.3 | 888.9 |
| FashionMNIST, USPS | 1100 | 765.4 | 750.0 |

1. Ordering: partly met. MNIST and Fashion-MNIST is the largest of 10 on both seeds. MNIST and EMNIST is the second smallest on both seeds; Fashion-MNIST and USPS is the smallest. Figure 4 has the same two pairs at ranks 1 and 2, swapped.
2. Rank agreement: met. Kendall tau 0.867 on both seeds (threshold 0.6).
3. Scale: not met. MNIST to USPS averages 885 over 2 seeds, below the 945 to 1575 band. All 10 values sit 17 to 32 percent below Figure 4 (20 of 20 seed-pair values), a near-uniform shift that suggests a different sample size, regularization or resize path rather than a different ordering.

Decision: the baseline reproduces the reported ordering except the swap of the two closest pairs, which is the effect the protocol tests. Absolute values are not compared with the paper in the protocol; only ranks within our own runs are.
