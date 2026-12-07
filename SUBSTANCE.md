# Substance

## What an expert learns

In the code-default OTDD setting at 1000 images per dataset, Fashion-MNIST and USPS is the closest of 10 *NIST pairs on 3 of 3 seeds, and per-image standardization moves it only to rank 2, so mean pixel intensity does not explain its closeness.

## Strongest objection

Standardization also changes the feature geometry that the Gaussian label term is built on, so a +1 shift cannot separate "intensity is not the cause" from "the transform removed intensity and added a different similarity". Under standardization the two closest pairs differ by 0.024, 0.009 and 0.005, and only one sample size and one entreg were tried, so the rank 1 versus rank 2 placement could move under the paper's unstated Figure 4 settings.

## Auditor verdict

Accept. Auditor, stage 17, 2026-12-02. 12 of 12 claims in claims.json trace to existing evidence files and JSON pointers, and the C11 gaps (0.024, 0.009, 0.005) were recomputed from results/eval-standardized/progress.jsonl. The result is small (a +1 rank shift, verdict tie under the sealed rule), but it is pre-registered, validated, rerun with 90 of 90 values identical, and stated with its denominators. The expert sentence reads "does not explain" where the evidence supports "standardization did not move it far"; the strongest objection above states that limit, so it stands as written.
