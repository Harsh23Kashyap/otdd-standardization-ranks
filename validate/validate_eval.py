"""Independent validator for the evaluation arms.

Reads only raw progress.jsonl and done.json files, PROTOCOL.md rules and the Figure 4 table in
BASELINE_FIDELITY.md (read from the paper's rendered figure). Imports nothing from src/ or scripts/.
Recomputes the primary endpoint and every reported count, compares them with results/eval-summary.json,
then plants corruptions and requires each to be rejected.

Usage: python3 validate/validate_eval.py [--raw DIR --std DIR --summary FILE --out FILE]
"""
import argparse
import copy
import hashlib
import json
import math
import os
import re
import sys

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CACHE = os.path.join(os.path.dirname(os.path.dirname(PKG)), "cache", "datasets")
NAMES = ["MNIST", "EMNIST", "FashionMNIST", "KMNIST", "USPS"]
PAIRS = [(NAMES[i], NAMES[j]) for i in range(5) for j in range(i + 1, 5)]
SEEDS = [100, 101, 102]
TARGET, CLOSEST, FARTHEST = ("FashionMNIST", "USPS"), ("MNIST", "EMNIST"), ("MNIST", "FashionMNIST")


def sha(path):
    with open(path, "rb") as f:
        return hashlib.sha256(f.read()).hexdigest()


def read_jsonl(path):
    with open(path) as f:
        return [json.loads(line) for line in f if line.strip()]


def fig4():
    text = open(os.path.join(PKG, "BASELINE_FIDELITY.md")).read()
    vals = {}
    for a, b, v in re.findall(r"^\| (\w+), (\w+) \| ([0-9.]+) \|$", text, re.M):
        vals[(a, b)] = float(v)
    return vals


def kendall(xs, ys):
    s = 0
    for i in range(len(xs)):
        for j in range(i + 1, len(xs)):
            s += ((xs[i] > xs[j]) - (xs[i] < xs[j])) * ((ys[i] > ys[j]) - (ys[i] < ys[j]))
    n = len(xs)
    return s / (n * (n - 1) / 2)


def rank_of(values, pair):
    order = sorted(PAIRS, key=lambda p: values[p])
    return order.index(pair) + 1


def verdict(shifts, raw_ranks):
    m = sum(shifts) / len(shifts)
    if max(raw_ranks) - min(raw_ranks) > 3:
        return "inconclusive"
    if m >= 3 and min(shifts) >= 2:
        return "supports"
    if abs(m) <= 1:
        return "tie"
    return "inconclusive"


def matrices(rows, standardize, lambdas, checks, tag):
    """Group rows into {(seed, lambda_y): {pair: otdd}} and check identities and membership."""
    out, expected_order = {}, []
    for s in SEEDS:
        for lam in lambdas:
            for p in PAIRS:
                expected_order.append((s, lam, p))
    ident_bad = [r for r in rows if r.get("split") != "test" or r.get("n") != 1000 or r.get("entreg") != 0.1
                 or r.get("standardize") is not standardize]
    checks.append({"name": f"{tag}: split test, n 1000, entreg 0.1, standardize {standardize} on every row",
                   "ok": not ident_bad, "detail": f"{len(ident_bad)} of {len(rows)} rows differ"})
    checks.append({"name": f"{tag}: row count", "ok": len(rows) == len(expected_order),
                   "detail": f"{len(rows)} rows, expected {len(expected_order)} (3 seeds x {len(lambdas)} lambda_y x 10 pairs)"})
    got_order = [(r.get("seed"), r.get("lambda_y"), (r.get("a"), r.get("b"))) for r in rows]
    checks.append({"name": f"{tag}: membership and order (seed, lambda_y, pair) as the runner writes it",
                   "ok": got_order == expected_order,
                   "detail": "matches" if got_order == expected_order else
                   f"{sum(1 for x, y in zip(got_order, expected_order) if x != y)} positions differ, "
                   f"{len(set(got_order))} unique keys"})
    bad_val = [r for r in rows if not (isinstance(r.get("otdd"), (int, float)) and math.isfinite(r["otdd"]) and r["otdd"] > 0)]
    checks.append({"name": f"{tag}: every OTDD finite and positive", "ok": not bad_val, "detail": f"{len(bad_val)} bad"})
    for r in rows:
        out.setdefault((r.get("seed"), r.get("lambda_y")), {})[(r.get("a"), r.get("b"))] = r.get("otdd")
    return out


def validate(raw_rows, std_rows, raw_done, std_done, summary):
    checks = []
    f4 = fig4()
    checks.append({"name": "Figure 4 table has 10 pairs", "ok": sorted(f4) == sorted(PAIRS), "detail": f"{len(f4)} pairs"})
    for tag, done, lam, st in (("raw", raw_done, [1.0, 0.0], False), ("standardized", std_done, [1.0], True)):
        a = done.get("args", {})
        ok = (a.get("split") == "test" and a.get("n") == 1000 and a.get("seeds") == SEEDS and a.get("lambda_y") == lam
              and a.get("entreg") == 0.1 and a.get("standardize") is st
              and done.get("otdd_commit", "").startswith("72f1b22"))
        checks.append({"name": f"{tag}: done.json args match PROTOCOL.md Methods", "ok": ok, "detail": json.dumps(a)})
    raw = matrices(raw_rows, False, [1.0, 0.0], checks, "raw")
    std = matrices(std_rows, True, [1.0], checks, "standardized")
    if not all(c["ok"] for c in checks):
        return checks, None

    # recompute every summary row from raw values
    recomputed_rows = []
    for st, mats in ((False, raw), (True, std)):
        for (seed, lam), vals in mats.items():
            recomputed_rows.append({
                "standardize": st, "lambda_y": lam, "seed": seed,
                "tau_vs_fig4": round(kendall([vals[p] for p in PAIRS], [f4[p] for p in PAIRS]), 3),
                "target_rank": rank_of(vals, TARGET), "closest_rank": rank_of(vals, CLOSEST),
                "farthest_rank": rank_of(vals, FARTHEST),
                "min_pair": list(min(PAIRS, key=lambda p: vals[p])),
                "values": {f"{a}-{b}": round(vals[(a, b)], 2) for a, b in PAIRS}})
    key = lambda r: (r["standardize"], r["lambda_y"], r["seed"])  # noqa: E731
    srows = {key(r): r for r in summary.get("rows", [])}
    checks.append({"name": "summary has one row per arm, lambda_y and seed", "ok": len(srows) == len(recomputed_rows) == 9
                   and len(summary.get("rows", [])) == 9, "detail": f"{len(summary.get('rows', []))} summary rows, 9 expected"})
    mism = []
    for r in recomputed_rows:
        s = srows.get(key(r))
        if s is None:
            mism.append(f"{key(r)} missing")
            continue
        for k in ("tau_vs_fig4", "target_rank", "closest_rank", "farthest_rank", "min_pair"):
            if s.get(k) != r[k]:
                mism.append(f"{key(r)} {k}: summary {s.get(k)} recomputed {r[k]}")
        for pk, v in r["values"].items():
            if abs(s.get("values", {}).get(pk, float("nan")) - v) > 0.005 + 1e-9:
                mism.append(f"{key(r)} {pk}: summary {s.get('values', {}).get(pk)} recomputed {v}")
    checks.append({"name": "every summary rank, tau, min pair and rounded value matches the raw recomputation",
                   "ok": not mism, "detail": "; ".join(mism[:5]) or "all 9 rows match"})

    raw_ranks = [rank_of(raw[(s, 1.0)], TARGET) for s in SEEDS]
    std_ranks = [rank_of(std[(s, 1.0)], TARGET) for s in SEEDS]
    shifts = [b - a for a, b in zip(raw_ranks, std_ranks)]
    mean = sum(shifts) / 3
    v = verdict(shifts, raw_ranks)
    ep = summary.get("endpoint", {})
    ok = ep.get("seeds") == SEEDS and ep.get("shifts") == shifts and abs(ep.get("mean_shift", 1e9) - mean) < 1e-9 and ep.get("verdict") == v
    checks.append({"name": "primary endpoint (rank shift of FashionMNIST-USPS, standardized minus raw, lambda_y 1)",
                   "ok": ok, "detail": f"recomputed shifts {shifts}, mean {mean}, verdict {v}; summary {ep}"})

    closest_std = sum(1 for s in SEEDS if min(PAIRS, key=lambda p: std[(s, 1.0)][p]) == CLOSEST)
    share_target = [raw[(s, 0.0)][TARGET] / raw[(s, 1.0)][TARGET] for s in SEEDS]
    share_med = []
    for s in SEEDS:
        others = sorted(raw[(s, 0.0)][p] / raw[(s, 1.0)][p] for p in PAIRS if p != TARGET)
        share_med.append(others[4])
    recomputed = {
        "primary_endpoint": mean, "shifts": shifts, "raw_target_ranks": raw_ranks, "standardized_target_ranks": std_ranks,
        "verdict": v,
        "tau_raw_lambda1": [round(kendall([raw[(s, 1.0)][p] for p in PAIRS], [f4[p] for p in PAIRS]), 3) for s in SEEDS],
        "tau_standardized": [round(kendall([std[(s, 1.0)][p] for p in PAIRS], [f4[p] for p in PAIRS]), 3) for s in SEEDS],
        "mnist_emnist_closest_standardized": f"{closest_std} of 3",
        "raw_target_value_lambda1": [round(raw[(s, 1.0)][TARGET]) for s in SEEDS],
        "raw_target_value_lambda0": [round(raw[(s, 0.0)][TARGET]) for s in SEEDS],
        "feature_share_target": [round(x, 3) for x in share_target],
        "feature_share_median_other9": [round(x, 3) for x in share_med],
        "rows_raw": len(raw_rows), "rows_standardized": len(std_rows),
    }
    return checks, recomputed


def corruptions(raw_rows, std_rows, raw_done, std_done, summary):
    def run(r, s, sm):
        c, _ = validate(r, s, raw_done, std_done, sm)
        return not all(x["ok"] for x in c)

    tests = []
    r = copy.deepcopy(raw_rows); r[0], r[1] = r[1], r[0]
    tests.append({"name": "reorder: swap the first two raw rows", "rejected": run(r, std_rows, summary)})
    r = copy.deepcopy(raw_rows); r[0]["otdd"], r[1]["otdd"] = r[1]["otdd"], r[0]["otdd"]
    tests.append({"name": "reorder: swap two OTDD values between pairs", "rejected": run(r, std_rows, summary)})
    r = copy.deepcopy(raw_rows); r[8]["otdd"] *= 1.2
    tests.append({"name": "score change: raw FashionMNIST-USPS seed 100 times 1.2", "rejected": run(r, std_rows, summary)})
    sm = copy.deepcopy(summary); sm["endpoint"]["shifts"] = [3, 3, 3]; sm["endpoint"]["mean_shift"] = 3.0
    tests.append({"name": "score change: endpoint shifts edited to 3", "rejected": run(raw_rows, std_rows, sm)})
    s = copy.deepcopy(std_rows); s.pop(5)
    tests.append({"name": "membership change: drop one standardized row", "rejected": run(raw_rows, s, summary)})
    s = copy.deepcopy(std_rows); s[5] = copy.deepcopy(s[4])
    tests.append({"name": "membership change: duplicate a row over another pair", "rejected": run(raw_rows, s, summary)})
    r = copy.deepcopy(raw_rows); r[3]["seed"] = 103
    tests.append({"name": "membership change: seed 103 substituted", "rejected": run(r, std_rows, summary)})
    s = copy.deepcopy(std_rows); s[2]["standardize"] = False
    tests.append({"name": "label flip: standardize flag false on one standardized row", "rejected": run(raw_rows, s, summary)})
    r = copy.deepcopy(raw_rows); r[2]["lambda_y"] = 0.0
    tests.append({"name": "label flip: lambda_y 1 relabelled 0", "rejected": run(r, std_rows, summary)})
    r = copy.deepcopy(raw_rows); r[0]["split"] = "train"
    tests.append({"name": "split change: one row from the train split", "rejected": run(r, std_rows, summary)})
    return tests


def hash_checks(check_data=True):
    checks = []
    freeze = json.load(open(os.path.join(PKG, "results", "freeze.json")))
    blob = json.dumps(freeze)
    dh = sha(os.path.join(PKG, "environment", "data.sha256"))
    checks.append({"name": "environment/data.sha256 matches the seal", "ok": dh in blob, "detail": dh})
    if not check_data:
        return checks
    bad, n = [], 0
    for line in open(os.path.join(PKG, "environment", "data.sha256")):
        parts = line.split()
        if len(parts) != 2 or ("t10k" not in parts[1] and "test" not in parts[1]):
            continue
        n += 1
        p = os.path.join(CACHE, parts[1])
        if not os.path.exists(p) or sha(p) != parts[0]:
            bad.append(parts[1])
    checks.append({"name": "test-split data files match environment/data.sha256", "ok": n > 0 and not bad,
                   "detail": f"{n - len(bad)} of {n} files match; mismatched or missing: {bad}"})
    return checks


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--raw", default="results/eval-raw")
    ap.add_argument("--std", default="results/eval-standardized")
    ap.add_argument("--summary", default="results/eval-summary.json")
    ap.add_argument("--out", default="results/eval-validation.json")
    ap.add_argument("--skip-data", action="store_true",
                    help="skip the dataset hash check, for copies without the shared cache/datasets folder")
    a = ap.parse_args()
    paths = {p: os.path.join(PKG, p) for p in (f"{a.raw}/progress.jsonl", f"{a.raw}/done.json", f"{a.std}/progress.jsonl",
                                                 f"{a.std}/done.json", a.summary)}
    raw_rows, std_rows = read_jsonl(paths[f"{a.raw}/progress.jsonl"]), read_jsonl(paths[f"{a.std}/progress.jsonl"])
    raw_done, std_done = json.load(open(paths[f"{a.raw}/done.json"])), json.load(open(paths[f"{a.std}/done.json"]))
    summary = json.load(open(paths[a.summary]))
    checks, recomputed = validate(raw_rows, std_rows, raw_done, std_done, summary)
    checks += hash_checks(check_data=not a.skip_data)
    tests = corruptions(raw_rows, std_rows, raw_done, std_done, summary)
    rec = {"validator": "validate/validate_eval.py", "inputs": {p: sha(full) for p, full in paths.items()},
           "passed": all(c["ok"] for c in checks) and all(t["rejected"] for t in tests),
           "skipped": ["test-split data files match environment/data.sha256"] if a.skip_data else [],
           "checks": checks, "corruption_tests": tests, "recomputed": recomputed or {}}
    out = os.path.join(PKG, a.out)
    with open(out, "x") as f:
        json.dump(rec, f, indent=1)
    print(json.dumps({"passed": rec["passed"], "failed_checks": [c["name"] for c in checks if not c["ok"]],
                      "corruptions_rejected": f"{sum(t['rejected'] for t in tests)} of {len(tests)}",
                      "recomputed": recomputed}, indent=1))
    return 0 if rec["passed"] else 1


if __name__ == "__main__":
    sys.exit(main())
