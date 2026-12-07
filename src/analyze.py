"""Ranks, Kendall tau against Figure 4 and the primary endpoint from progress.jsonl files."""
import argparse
import json
import os
import sys
from collections import defaultdict

FIG4 = {
    ("MNIST", "EMNIST"): 1.04, ("MNIST", "FashionMNIST"): 1.74, ("MNIST", "KMNIST"): 1.41, ("MNIST", "USPS"): 1.26,
    ("EMNIST", "FashionMNIST"): 1.57, ("EMNIST", "KMNIST"): 1.28, ("EMNIST", "USPS"): 1.32,
    ("FashionMNIST", "KMNIST"): 1.67, ("FashionMNIST", "USPS"): 1.10, ("KMNIST", "USPS"): 1.30,
}
TARGET = ("FashionMNIST", "USPS")
CLOSEST = ("MNIST", "EMNIST")
FARTHEST = ("MNIST", "FashionMNIST")


def kendall_tau(xs, ys):
    n, s = len(xs), 0
    for i in range(n):
        for j in range(i + 1, n):
            s += ((xs[i] > xs[j]) - (xs[i] < xs[j])) * ((ys[i] > ys[j]) - (ys[i] < ys[j]))
    return s / (n * (n - 1) / 2)


def ranks(values):
    """Rank 1 is the smallest distance."""
    order = sorted(values, key=values.get)
    return {k: order.index(k) + 1 for k in values}


def load(path):
    """Return {(standardize, lambda_y, seed): {pair: otdd}}."""
    out = defaultdict(dict)
    with open(path) as f:
        for line in f:
            r = json.loads(line)
            out[(bool(r.get("standardize", False)), r["lambda_y"], r["seed"])][(r["a"], r["b"])] = r["otdd"]
    return out


def summarize(matrices):
    pairs = list(FIG4)
    rows = []
    for key, vals in sorted(matrices.items()):
        if len(vals) != len(pairs):
            continue
        rk = ranks(vals)
        rows.append({"standardize": key[0], "lambda_y": key[1], "seed": key[2],
                     "tau_vs_fig4": round(kendall_tau([vals[p] for p in pairs], [FIG4[p] for p in pairs]), 3),
                     "target_rank": rk[TARGET], "closest_rank": rk[CLOSEST], "farthest_rank": rk[FARTHEST],
                     "min_pair": min(vals, key=vals.get), "values": {f"{a}-{b}": round(v, 2) for (a, b), v in vals.items()}})
    return rows


def endpoint(rows):
    """Per-seed shift in the target pair's rank, standardized minus raw, both at lambda_y 1."""
    raw = {r["seed"]: r["target_rank"] for r in rows if not r["standardize"] and r["lambda_y"] == 1.0}
    std = {r["seed"]: r["target_rank"] for r in rows if r["standardize"] and r["lambda_y"] == 1.0}
    seeds = sorted(set(raw) & set(std))
    shifts = [std[s] - raw[s] for s in seeds]
    mean = sum(shifts) / len(shifts) if shifts else None
    if mean is None:
        verdict = "no paired seeds"
    elif mean >= 3 and min(shifts) >= 2:
        verdict = "supports"
    elif abs(mean) <= 1:
        verdict = "tie"
    else:
        verdict = "inconclusive"
    return {"seeds": seeds, "shifts": shifts, "mean_shift": mean, "verdict": verdict}


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("progress", nargs="+")
    ap.add_argument("--out")
    a = ap.parse_args(argv)
    merged = defaultdict(dict)
    for p in a.progress:
        for k, v in load(p).items():
            merged[k].update(v)
    rows = summarize(merged)
    result = {"rows": rows, "endpoint": endpoint(rows)}
    text = json.dumps(result, indent=1)
    if a.out:
        if os.path.exists(a.out):
            print(f"refusing to overwrite {a.out}", file=sys.stderr)
            return 2
        with open(a.out, "x") as f:
            f.write(text + "\n")
    print(text)
    return 0


if __name__ == "__main__":
    sys.exit(main())
