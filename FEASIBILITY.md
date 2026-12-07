# Feasibility

## Machine

Apple M4 Pro, 14 cores, 48 GB RAM, macOS, CPU only. Runs use 4 torch threads through `prt heavy`.

## Tools

| Tool | Version |
|---|---|
| Python | 3.13.14 (uv managed) |
| uv | 0.11.31 |
| torch | 2.12.1 |
| torchvision | 0.27.1 (installed as an otdd import dependency; its dataset downloaders are not used) |
| geomloss | 0.2.6 |
| POT | 0.9.5 |
| numpy, scipy | 2.2.6, 1.15.3 |
| pytest | 8.3.5 |

Lockfile: `environment/uv.lock` (sha256 0ea8ce99...aff2), resolved from `environment/pyproject.toml`.

## Install commands used

```
cd environment
uv lock
uv sync
```

otdd is not pip installed. The runner adds the shared clone at `cache/repos/microsoft_otdd` to `sys.path` and refuses to run unless `git rev-parse HEAD` returns 72f1b22d6c688e15db416194c9fe42262d927303. This skips otdd's setup.py dependency list (torchtext, opentsne, pykeops, cmake), none of which the reproduced path imports.

## Compatibility fix

otdd 72f1b22 calls `Tensor.symeig`, removed from torch after 1.9. The first development run failed on it (kept in `results/dev-baseline-seed0-failed-symeig/`). `src/run_pairs.py` installs a shim that maps `symeig` to `torch.linalg.eigh` with `UPLO='U'`, the old default. The upstream file is not edited.

## Inputs

Raw files downloaded from the original hosts into `cache/datasets/` on 2026-12-02; sha256 of all 18 files in `environment/data.sha256`.

| Dataset | Source | Train / test size |
|---|---|---|
| MNIST | already in the shared cache (idx files) | 60000 / 10000 |
| EMNIST letters | https://biometrics.nist.gov/cs_links/EMNIST/gzip.zip (zip sha256 kept in cache, letters files extracted, zip removed) | 124800 / 20800 |
| Fashion-MNIST | http://fashion-mnist.s3-website.eu-central-1.amazonaws.com/ | 60000 / 10000 |
| KMNIST | http://codh.rois.ac.jp/kmnist/dataset/kmnist/ | 60000 / 10000 |
| USPS | https://www.csie.ntu.edu.tw/~cjlin/libsvmtools/datasets/multiclass/ (usps.bz2, usps.t.bz2; the torchvision source) | 7291 / 2007 |

## Preflight

- All 10 loaders return the expected shapes and label ranges (0 to 9, EMNIST 0 to 25 after the 1-index shift).
- `pytest tests`: 8 of 8 passed.
- Timing: one 10-pair matrix at 1000 samples per dataset took about 2.5 minutes with lambda_y 1 (6 to 23 s per pair; EMNIST pairs are slowest with 26 classes) and about 1 s with lambda_y 0.
- Disk: 23 GB free at start; the new datasets add about 120 MB to the shared cache.
