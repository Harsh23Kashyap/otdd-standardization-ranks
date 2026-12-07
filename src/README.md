# src

Study code, sealed in results/freeze.json (do not edit without an amendment).

- run_pairs.py: computes the 10 pairwise OTDD values per seed and lambda_y, with an optional per-image standardization; writes progress.jsonl and done.json.
- nist_data.py: loads the five datasets from the shared cache and draws the seeded subsamples.
- analyze.py: ranks, rank shift of the Fashion-MNIST and USPS pair, Kendall tau against Figure 4, verdict.
