# Exposure ledger

Every look at data before and after the seal. The evaluation cohort (test splits) stays unseen until the sealed run.

| Date | Split | What was computed | Who saw it | Purpose |
|---|---|---|---|---|
| 2026-12-02 | train and test | shapes, label ranges and pixel means only (load smoke test) | stage 4 to 8 agent | check the loaders; no distances on test |
| 2026-12-02 | train (development slice) | raw OTDD, lambda_y 1 and 0, seeds 0 and 1, 1000 per dataset | stage 4 to 8 agent | baseline fidelity and discriminating-power check |
| 2026-12-02 | train (development slice) | per-image standardized OTDD, lambda_y 1, seeds 0 and 1 | stage 4 to 8 agent | discriminating-power check before the seal; this slice already shows a rank shift of +1 (tie) |
