"""Write public/data.json from validated results only. Fails if a validation did not pass or its input hash changed."""
import hashlib
import json
import os

PKG = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
OUT = os.path.join(os.path.dirname(__file__), "..", "public", "data.json")
DATASETS = ["MNIST", "EMNIST", "FashionMNIST", "KMNIST", "USPS"]
SEEDS = [100, 101, 102]
ARMS = {"raw": "results/eval-raw/progress.jsonl", "standardized": "results/eval-standardized/progress.jsonl"}


def sha256(path):
    return hashlib.sha256(open(path, "rb").read()).hexdigest()


def pairs():
    return [f"{a}-{b}" for i, a in enumerate(DATASETS) for b in DATASETS[i + 1:]]


def arm_rows(rel):
    """lambda_y 1 rows per seed: pair -> unrounded OTDD, and pair -> rank (1 is closest)."""
    rows = [json.loads(line) for line in open(os.path.join(PKG, rel))]
    out = {}
    for seed in SEEDS:
        values = {f"{r['a']}-{r['b']}": r["otdd"] for r in rows if r["seed"] == seed and r["lambda_y"] == 1.0}
        assert sorted(values) == sorted(pairs()), f"{rel} seed {seed} lacks pairs"
        order = sorted(values, key=values.get)
        out[str(seed)] = {"values": values, "ranks": {p: order.index(p) + 1 for p in values}}
    return out


def build():
    validations = [f for f in os.listdir(os.path.join(PKG, "results")) if f.endswith("-validation.json")]
    assert validations, "no validation results"
    for name in validations:
        rec = json.load(open(os.path.join(PKG, "results", name)))
        assert rec["passed"] is True, f"{name} did not pass"
        for rel, digest in rec["inputs"].items():
            assert sha256(os.path.join(PKG, rel)) == digest, f"{rel} changed after {name}"
    claims = json.load(open(os.path.join(PKG, "claims.json")))["claims"]
    data = {
        "schema": 1,
        "package_version": "1.0.0",
        "claims": [{k: c[k] for k in ("id", "text", "display_values")} for c in claims],
        "datasets": DATASETS,
        "pairs": pairs(),
        "seeds": SEEDS,
        "target_pair": "FashionMNIST-USPS",
        "paper_closest_pair": "MNIST-EMNIST",
        "arms": {arm: arm_rows(rel) for arm, rel in ARMS.items()},
        "sources": ARMS,
    }
    body = json.dumps(data, sort_keys=True)
    data["data_sha256"] = hashlib.sha256(body.encode()).hexdigest()
    return data


def main():
    data = build()
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w") as f:
        json.dump(data, f, indent=1)
    print("wrote", os.path.relpath(OUT, PKG))


if __name__ == "__main__":
    main()
