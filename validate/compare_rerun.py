"""Compare the clean rerun against the evaluation run under the PROTOCOL.md Rerun tolerance rule.

Rule: identical ranks for all 10 pairs in every arm, seed and lambda_y, and each OTDD within 1 percent.
Timings are excluded. Reads raw progress.jsonl files only; imports nothing from src/ or scripts/.
"""
import json
import os
import sys

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ARMS = [("eval-raw", "rerun-raw"), ("eval-standardized", "rerun-standardized")]
FIELDS = ["split", "n", "seed", "lambda_y", "entreg", "standardize", "a", "b"]


def load(name):
    with open(os.path.join(PKG, "results", name, "progress.jsonl")) as f:
        return [json.loads(line) for line in f if line.strip()]


def groups(rows):
    g = {}
    for r in rows:
        g.setdefault((r["seed"], r["lambda_y"]), {})[(r["a"], r["b"])] = r["otdd"]
    return g


def ranks(vals):
    return {p: i + 1 for i, p in enumerate(sorted(vals, key=vals.get))}


def main():
    diffs, n_vals, n_groups, max_rel = [], 0, 0, 0.0
    for orig, new in ARMS:
        a, b = load(orig), load(new)
        if [[r[k] for k in FIELDS] for r in a] != [[r[k] for k in FIELDS] for r in b]:
            diffs.append(f"{new}: row identities differ from {orig} ({len(b)} rows vs {len(a)})")
            continue
        ga, gb = groups(a), groups(b)
        for key in ga:
            n_groups += 1
            ra, rb = ranks(ga[key]), ranks(gb[key])
            if ra != rb:
                diffs.append(f"{new} seed {key[0]} lambda_y {key[1]}: ranks differ "
                             f"{[p for p in ra if ra[p] != rb[p]]}")
            for p, v in ga[key].items():
                n_vals += 1
                rel = abs(gb[key][p] - v) / abs(v)
                max_rel = max(max_rel, rel)
                if rel > 0.01:
                    diffs.append(f"{new} seed {key[0]} lambda_y {key[1]} {p}: {v} vs {gb[key][p]} ({rel:.4%})")
    rec = {
        "label": "clean rerun",
        "environment": "same locked environment/.venv (uv.lock, no new build); python -B, PYTHONDONTWRITEBYTECODE=1, "
                       "XDG_CACHE_HOME and TORCH_HOME set to an empty temporary directory; both arms run concurrently, 4 threads each",
        "commands": [
            "cd toolkit && python3 -m prt heavy -- python3 -B projects/study-129/scripts/rerun_clean.py",
            "environment/.venv/bin/python -B src/run_pairs.py --split test --n 1000 --seeds 100 101 102 --lambda-y 1 0 --out rerun-raw",
            "environment/.venv/bin/python -B src/run_pairs.py --split test --n 1000 --seeds 100 101 102 --lambda-y 1 --standardize --out rerun-standardized",
            "python3 -B validate/compare_rerun.py",
        ],
        "compared": ["results/eval-raw/progress.jsonl vs results/rerun-raw/progress.jsonl: " + ", ".join(FIELDS) + ", otdd, rank of each pair",
                     "results/eval-standardized/progress.jsonl vs results/rerun-standardized/progress.jsonl: same fields"],
        "excluded_fields": ["seconds"],
        "tolerances": {"rank": "exact, all 10 pairs per arm, seed and lambda_y", "otdd": "relative 0.01 (PROTOCOL.md Rerun tolerance)"},
        "counts": {"groups_compared": n_groups, "values_compared": n_vals, "max_relative_difference": max_rel},
        "matched": not diffs,
        "differences": diffs,
    }
    with open(os.path.join(PKG, "results", "rerun.json"), "x") as f:
        json.dump(rec, f, indent=1)
    print(json.dumps({k: rec[k] for k in ("matched", "counts", "differences")}, indent=1))
    return 0 if not diffs else 1


if __name__ == "__main__":
    sys.exit(main())
