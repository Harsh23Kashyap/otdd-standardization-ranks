# Ideas

## Candidates

1. Per-image standardization (zero mean, unit L2 norm) before OTDD, to test whether global intensity sets the pairwise ordering. Cheap: same code path, one preprocessing change.
2. Label-term ablation (lambda_y 0 against 1) to measure how much of each pairwise value and of the ordering comes from the class-conditional term.
3. Sample-size sweep of the full 10-pair ordering (Figure 9 covers one pair only).
4. Replace raw pixels with a fixed random-projection or pretrained embedding feature space and compare orderings.
5. Compare `gaussian_approx` with `exact` inner OT on the same slice to see whether the Gaussian model changes the ordering.

## Novelty check

Not searched (quick depth). The closest paper met in the reading is the source paper itself: Section 7 proposes other feature spaces and Appendix F (Figure 9) varies sample size and regularization for MNIST to USPS only. Neither tests an intensity-invariant transform or the ordering of all 10 pairs.

## Chosen hypothesis

Candidate 1, with candidate 2 as the mechanism check.

- Hypothesis: on raw pixels, Fashion-MNIST and USPS rank among the closest pairs because both have high mean pixel intensity and wide frame coverage, which the Euclidean feature term rewards. Removing per-image mean and scale should push that pair up the ranking and leave MNIST and EMNIST as the closest pair.
- Mechanism link: the feature term is about half of OTDD on every pair in the development slice, and per-image standardization removes exactly the mean and contrast component of that term while keeping stroke shape.
- Outcomes that can be told apart: (a) the pair's mean rank rises by 3 or more positions out of 10: supports the hypothesis; (b) the rank changes by at most 1: intensity does not explain it; (c) a change of 2: inconclusive.
