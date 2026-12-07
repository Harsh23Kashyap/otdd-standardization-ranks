"""Pairwise OTDD over the five *NIST datasets with the official otdd code (gaussian_approx, debiased Sinkhorn).

Development runs (--split train) are allowed before the seal. Evaluation runs (--split test) refuse to
start unless results/freeze.json matches. No run overwrites an existing output directory.
"""
import argparse
import itertools
import json
import os
import subprocess
import sys
import time

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TOOLKIT = "../../toolkit"
OTDD_SRC = "../../cache/repos/microsoft_otdd"
OTDD_COMMIT = "72f1b22d6c688e15db416194c9fe42262d927303"
sys.path.insert(0, TOOLKIT)
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from prt import integrity  # noqa: E402


def pairs(names):
    return list(itertools.combinations(names, 2))


def preflight(split, out_dir):
    problems = []
    if split == "test":
        if not os.path.exists(os.path.join(PKG, "results", "freeze.json")):
            problems.append("evaluation run needs results/freeze.json")
        else:
            problems += integrity.check_seal(PKG)
    if os.path.exists(out_dir):
        problems.append(f"output exists, refusing to overwrite: {out_dir}")
    head = subprocess.run(["git", "-C", OTDD_SRC, "rev-parse", "HEAD"], capture_output=True, text=True).stdout.strip()
    if head != OTDD_COMMIT:
        problems.append(f"otdd clone at {head}, expected {OTDD_COMMIT}")
    return problems


def _symeig_shim():
    """otdd 72f1b22 calls Tensor.symeig, removed after torch 1.9; symeig defaulted to the upper triangle."""
    import torch

    def symeig(self, eigenvectors=False, upper=True):
        uplo = "U" if upper else "L"
        if eigenvectors:
            return torch.linalg.eigh(self, UPLO=uplo)
        return torch.linalg.eigvalsh(self, UPLO=uplo), torch.empty(0)
    torch.Tensor.symeig = symeig


def one_pair(a, b, data, n, seed, lambda_y, entreg):
    import numpy as np
    import torch
    from otdd.pytorch.distance import DatasetDistance
    import nist_data

    np.random.seed(seed)
    torch.manual_seed(seed)
    xa, ya = nist_data.subsample(*data[a], n, seed)
    xb, yb = nist_data.subsample(*data[b], n, seed + 1)
    dist = DatasetDistance(nist_data.TensorSet(xa, ya), nist_data.TensorSet(xb, yb),
                           inner_ot_method="gaussian_approx", debiased_loss=True, p=2, entreg=entreg,
                           λ_x=1.0, λ_y=lambda_y, sqrt_method="spectral", device="cpu", verbose=0)
    t0 = time.time()
    d = float(dist.distance(maxsamples=n))
    return d, round(time.time() - t0, 2)


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--split", choices=["train", "test"], required=True)
    ap.add_argument("--n", type=int, required=True, help="samples per dataset")
    ap.add_argument("--seeds", type=int, nargs="+", required=True)
    ap.add_argument("--lambda-y", type=float, nargs="+", default=[1.0])
    ap.add_argument("--entreg", type=float, default=0.1)
    ap.add_argument("--standardize", action="store_true", help="per-image zero mean, unit norm before OTDD")
    ap.add_argument("--out", required=True, help="new directory under results/")
    a = ap.parse_args(argv)
    out_dir = os.path.join(PKG, "results", a.out)
    problems = preflight(a.split, out_dir)
    if problems:
        print("\n".join(problems), file=sys.stderr)
        return 2
    sys.path.insert(0, OTDD_SRC)
    import torch
    import nist_data
    torch.set_num_threads(4)
    _symeig_shim()
    data = {name: nist_data.load(name, a.split) for name in nist_data.NAMES}
    if a.standardize:
        data = {k: (nist_data.standardize_per_image(x), y) for k, (x, y) in data.items()}
    os.makedirs(out_dir)
    progress = os.path.join(out_dir, "progress.jsonl")
    for seed in a.seeds:
        for lam in a.lambda_y:
            for x, y in pairs(nist_data.NAMES):
                d, secs = one_pair(x, y, data, a.n, seed, lam, a.entreg)
                integrity.append_progress(progress, {"split": a.split, "n": a.n, "seed": seed, "lambda_y": lam,
                                                     "entreg": a.entreg, "standardize": a.standardize, "a": x, "b": y, "otdd": d, "seconds": secs})
                print(f"seed={seed} lambda_y={lam} {x}-{y} {d:.2f} ({secs}s)", flush=True)
    with integrity.open_new(os.path.join(out_dir, "done.json")) as f:
        json.dump({"args": vars(a), "torch": torch.__version__, "otdd_commit": OTDD_COMMIT}, f, indent=1)
    return 0


if __name__ == "__main__":
    sys.exit(main())
