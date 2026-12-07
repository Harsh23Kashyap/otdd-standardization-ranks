# Claims

Every sentence and number for the site or the email, with its evidence label and pointers. Evaluation: test splits, seeds 100, 101 and 102, 1000 images per dataset.

## C1

On 3 of 3 seeds, per-image standardization moved the Fashion-MNIST and USPS pair from rank 1 to rank 2 of 10 OTDD pairs, a shift of +1 each time.

- Label: actual local execution
- Evidence: `results/eval-summary.json#/endpoint/shifts`, `results/eval-validation.json#/recomputed/standardized_target_ranks`
- Display values: 3, 1, 2, 10, +1

## C2

The pre-registered target was a mean shift of at least 3 with every seed at least 2; the mean shift was 1.0, a tie under the rule.

- Label: separately implemented local validation
- Evidence: `results/eval-summary.json#/endpoint/mean_shift`, `results/eval-validation.json#/recomputed/verdict`, `PROTOCOL.md`
- Display values: 3, 2, 1.0, 1

## C3

On raw pixels Fashion-MNIST and USPS was the closest pair on 3 of 3 seeds, with OTDD 758, 750 and 737; Figure 4 of the paper puts MNIST and EMNIST closest.

- Label: actual local execution
- Evidence: `results/eval-validation.json#/recomputed/raw_target_value_lambda1`, `results/eval-validation.json#/recomputed/raw_target_ranks`, `BASELINE_FIDELITY.md`
- Display values: 3, 758, 750, 737, 4

## C4

Kendall tau between the raw matrix and the 10 Figure 4 values was 0.778, 0.822 and 0.778; under standardization it fell to 0.378, 0.289 and 0.244.

- Label: actual local execution
- Evidence: `results/eval-validation.json#/recomputed/tau_raw_lambda1`, `results/eval-validation.json#/recomputed/tau_standardized`
- Display values: 10, 4, 0.778, 0.822, 0.378, 0.289, 0.244

## C5

Under standardization MNIST and EMNIST was the closest pair on 3 of 3 seeds.

- Label: actual local execution
- Evidence: `results/eval-validation.json#/recomputed/mnist_emnist_closest_standardized`
- Display values: 3

## C6

The feature term carried 0.467 of the target pair's raw OTDD on each seed, against a median of 0.497 to 0.499 for the other 9 pairs.

- Label: separately implemented local validation
- Evidence: `results/eval-validation.json#/recomputed/feature_share_target`, `results/eval-validation.json#/recomputed/feature_share_median_other9`
- Display values: 0.467, 0.497, 0.499, 9

## C7

With the feature term alone, the target pair's OTDD was 354, 350 and 344, the smallest of 10 on 3 of 3 seeds.

- Label: actual local execution
- Evidence: `results/eval-validation.json#/recomputed/raw_target_value_lambda0`, `results/eval-summary.json#/rows/0/target_rank`
- Display values: 354, 350, 344, 10, 3

## C8

All 10 development-slice values sat 17 to 32 percent below Figure 4, which does not state its sample size or regularization; we used 1000 images per dataset and entreg 0.1.

- Label: actual local execution
- Evidence: `BASELINE_FIDELITY.md`, `results/dev-summary.json`
- Display values: 10, 17, 32, 4, 1000, 0.1

## C9

An independent validator passed 16 of 16 checks and rejected 10 of 10 planted corruptions.

- Label: separately implemented local validation
- Evidence: `results/eval-validation.json#/checks`, `results/eval-validation.json#/corruption_tests`
- Display values: 16, 10

## C10

A clean rerun reproduced 90 of 90 values and 9 of 9 rank orders, with a maximum relative difference of 0.0.

- Label: clean rerun
- Evidence: `results/rerun.json#/counts`
- Display values: 90, 9, 0.0

## C11

Under standardization the gap between the two closest pairs was 0.024, 0.009 and 0.005 on the 3 seeds, so rank 1 versus rank 2 is the least stable comparison.

- Label: actual local execution
- Evidence: `results/eval-standardized/progress.jsonl`
- Display values: 0.024, 0.009, 0.005, 3, 1, 2

## C12

Exact inner OT, a sample-size sweep and the transfer-learning experiments of Figures 5 to 8 were not run.

- Label: unrun
- Evidence: `PROTOCOL.md`
- Display values: 5, 8
