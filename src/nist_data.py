"""Load the five *NIST datasets from the shared cache as normalized 28 x 28 float tensors."""
import bz2
import gzip
import os

import numpy as np
import torch
import torch.nn.functional as F

CACHE = "../../cache/datasets"
NAMES = ["MNIST", "EMNIST", "FashionMNIST", "KMNIST", "USPS"]
# Same constants as otdd DATASET_NORMALIZATION for every *NIST set.
MEAN, STD = 0.1307, 0.3081

_IDX = {
    "MNIST": ("mnist", "train-images-idx3-ubyte.gz", "train-labels-idx1-ubyte.gz",
              "t10k-images-idx3-ubyte.gz", "t10k-labels-idx1-ubyte.gz", 0),
    "FashionMNIST": ("fashion-mnist", "train-images-idx3-ubyte.gz", "train-labels-idx1-ubyte.gz",
                     "t10k-images-idx3-ubyte.gz", "t10k-labels-idx1-ubyte.gz", 0),
    "KMNIST": ("kmnist", "train-images-idx3-ubyte.gz", "train-labels-idx1-ubyte.gz",
               "t10k-images-idx3-ubyte.gz", "t10k-labels-idx1-ubyte.gz", 0),
    # EMNIST letters labels are 1-indexed; torchvision keeps the raw (transposed) image layout, so do we.
    "EMNIST": ("emnist", "emnist-letters-train-images-idx3-ubyte.gz", "emnist-letters-train-labels-idx1-ubyte.gz",
               "emnist-letters-test-images-idx3-ubyte.gz", "emnist-letters-test-labels-idx1-ubyte.gz", 1),
}


def _read_idx(path, offset):
    with gzip.open(path, "rb") as f:
        return np.frombuffer(f.read(), dtype=np.uint8, offset=offset)


def _usps(split):
    name = "usps.bz2" if split == "train" else "usps.t.bz2"
    xs, ys = [], []
    with bz2.open(os.path.join(CACHE, "usps", name), "rt") as f:
        for line in f:
            parts = line.split()
            ys.append(int(float(parts[0])) - 1)
            row = np.zeros(256, dtype=np.float32)
            for kv in parts[1:]:
                k, v = kv.split(":")
                row[int(k) - 1] = float(v)
            xs.append(row)
    # Same pixel mapping as torchvision USPS: [-1, 1] to uint8, then resize 16 to 28 as in the paper (Table 1).
    img = ((np.stack(xs) + 1.0) / 2.0 * 255.0).astype(np.uint8).astype(np.float32) / 255.0
    t = torch.from_numpy(img).reshape(-1, 1, 16, 16)
    t = F.interpolate(t, size=(28, 28), mode="bilinear", align_corners=False)
    return t, torch.tensor(ys, dtype=torch.long)


def load(name, split):
    if name == "USPS":
        x, y = _usps(split)
    else:
        sub, tri, trl, tei, tel, shift = _IDX[name]
        imgs, labs = (tri, trl) if split == "train" else (tei, tel)
        x = torch.from_numpy(_read_idx(os.path.join(CACHE, sub, imgs), 16).copy()).float().reshape(-1, 1, 28, 28) / 255.0
        y = torch.from_numpy(_read_idx(os.path.join(CACHE, sub, labs), 8).astype(np.int64) - shift)
    return (x - MEAN) / STD, y


def standardize_per_image(x):
    """Zero mean and unit L2 norm per image: removes global intensity and contrast, keeps shape."""
    flat = x.reshape(len(x), -1)
    flat = flat - flat.mean(dim=1, keepdim=True)
    flat = flat / flat.norm(dim=1, keepdim=True).clamp_min(1e-8)
    return flat.reshape(x.shape)


def subsample(x, y, n, seed):
    g = np.random.default_rng(seed)
    idx = np.sort(g.choice(len(y), size=min(n, len(y)), replace=False))
    return x[idx], y[idx]


class TensorSet(torch.utils.data.Dataset):
    """Minimal dataset with a .targets attribute, which otdd reads to find the classes."""

    def __init__(self, x, y):
        self.data, self.targets = x, y
        self.classes = [str(c) for c in sorted(set(y.tolist()))]

    def __len__(self):
        return len(self.targets)

    def __getitem__(self, i):
        return self.data[i], self.targets[i]
