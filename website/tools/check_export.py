"""Accept a pair record exported by the site only if it matches the shipped data.json exactly.

Usage: python3 website/tools/check_export.py <export.json>  (run from the package root)
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "..", "dist", "data.json")


def check(path):
    rec = json.load(open(path))
    data = json.load(open(DATA))
    problems = []
    for key in ("schema", "package_version", "data_sha256"):
        if rec.get(key) != data.get(key):
            problems.append(f"{key} does not match data.json")
    known = {c["id"] for c in data["claims"]}
    if not rec.get("claim_ids") or not set(rec["claim_ids"]) <= known:
        problems.append("claim_ids missing or unknown")
    for side in ("pair", "compare"):
        entry = rec.get(side) or {}
        name = entry.get("name")
        if name not in data["pairs"]:
            problems.append(f"{side}: unknown pair {name!r}")
            continue
        for arm in ("raw", "standardized"):
            for seed in data["seeds"]:
                got = entry.get(arm, {}).get(str(seed), {})
                want = data["arms"][arm][str(seed)]
                if got.get("rank") != want["ranks"][name] or got.get("otdd") != want["values"][name]:
                    problems.append(f"{side} {name} {arm} seed {seed} differs from data.json")
    if rec.get("seed") not in data["seeds"]:
        problems.append("seed not in data.json")
    return problems


if __name__ == "__main__":
    found = check(sys.argv[1])
    for p in found:
        print("FAIL", p)
    print("export check", "FAIL" if found else "PASS")
    sys.exit(1 if found else 0)
