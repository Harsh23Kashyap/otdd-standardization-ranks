# Gap

## Demonstrated

- The paper defines OTDD, an optimal transport distance between labeled datasets whose ground cost adds a feature distance and a Wasserstein distance between class-conditional feature distributions (Eq. 5 and 6), and a fast version that models each class as a Gaussian (d_OT-N, Eq. 7).
- On five *NIST datasets in raw 784-pixel space (Figure 4), it reports a 5 x 5 distance matrix in which MNIST and EMNIST letters is the closest of 10 pairs (1.04 x 10^3) and MNIST and Fashion-MNIST the farthest (1.74 x 10^3).
- It reports that OTDD correlates with transfer benefit for LeNet-5 over 20 directed pairs (Figure 5, rho -0.59, p 0.02) and that the MNIST to USPS value stabilizes at 1000 or more samples (Figure 9).
- Assumptions: equal feature dimension across datasets, Gaussian class-conditionals for the fast version, and Euclidean distance on normalized pixels as the feature cost. The sample size and regularization behind Figure 4 are not stated.

## Reproducible here

- The Figure 4 matrix, with the official code (MIT, commit 72f1b22), on CPU in about 2.5 minutes per 10-pair matrix at 1000 samples per dataset (measured on the development slice).
- The transfer experiments of Figures 5 to 8 need model training over many pairs and seeds and are out of the time box.

## Weakness

- On our development slice (train splits, 1000 samples per dataset, seed 0), the closest pair is Fashion-MNIST and USPS (765) and not MNIST and EMNIST (834). Figure 4 already shows Fashion-MNIST and USPS as the second closest (1.10), which contradicts the text's statement that Fashion-MNIST is far from all others.
- The feature term on raw pixels is about half of the full OTDD on every pair in that slice (label-free value 357 to 600 against 765 to 1200), so global pixel statistics can set the ordering. USPS images, upsampled from 16 x 16, and Fashion-MNIST images both cover more of the frame than MNIST digits (mean normalized pixel 0.38 and 0.50 against 0.00 on the train splits).
- The paper does not test whether the ordering survives a feature space that removes global intensity.

## Prior work

- Section 7 of the paper names richer class models and other feature spaces (embeddings) as future work but does not test intensity-invariant pixels.
- Appendix F (Figure 9) studies sample size and regularization for one pair only, not the ordering across pairs.
- No later work was searched at quick depth; see IDEAS.md.

## Outcomes

- Useful: per-image standardization moves Fashion-MNIST and USPS up the ranking by 3 or more positions and makes MNIST and EMNIST the closest pair, which would show that the reported ordering partly reflects pixel intensity statistics.
- Tie: the rank of Fashion-MNIST and USPS changes by at most 1 position, so intensity is not what places that pair low.
- Failure: the evaluation cohort cannot reproduce a stable raw ordering (seed-to-seed rank of the pair spans more than 3 positions), so no comparison is meaningful.
