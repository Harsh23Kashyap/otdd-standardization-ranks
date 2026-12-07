"""Compare every field in dist/data.json back to claims.json and results/. Exit 1 on any difference."""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
from project_data import build  # noqa: E402

DIST = os.path.join(os.path.dirname(__file__), "..", "dist", "data.json")


def main():
    shipped = json.load(open(DIST))
    fresh = build()
    problems = [f"field {k} differs from a fresh projection" for k in sorted(set(shipped) | set(fresh)) if shipped.get(k) != fresh.get(k)]
    sv = json.load(open(os.path.join(os.path.dirname(__file__), "..", "..", "results", "eval-validation.json")))["recomputed"]
    t = shipped["target_pair"]
    if [shipped["arms"]["raw"][str(s)]["ranks"][t] for s in shipped["seeds"]] != sv["raw_target_ranks"]:
        problems.append("raw target ranks differ from the validator")
    if [shipped["arms"]["standardized"][str(s)]["ranks"][t] for s in shipped["seeds"]] != sv["standardized_target_ranks"]:
        problems.append("standardized target ranks differ from the validator")
    for p in problems:
        print("FAIL", p)
    print("projection check", "FAIL" if problems else "PASS")
    sys.exit(1 if problems else 0)


if __name__ == "__main__":
    main()
