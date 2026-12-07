"""Run the three PROTOCOL.md Methods commands in order, one gzip receipt per command, plus a progress JSONL.

Not sealed: it only invokes the sealed scripts. The interpreter is environment/.venv/bin/python (see AMENDMENT-1.md).
"""
import json
import os
import sys
import time

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, "../../toolkit")
from prt import integrity  # noqa: E402

PY = os.path.join(PKG, "environment", ".venv", "bin", "python")
COMMANDS = [
    ("eval-raw", [PY, "src/run_pairs.py", "--split", "test", "--n", "1000", "--seeds", "100", "101", "102",
                  "--lambda-y", "1", "0", "--out", "eval-raw"]),
    ("eval-standardized", [PY, "src/run_pairs.py", "--split", "test", "--n", "1000", "--seeds", "100", "101", "102",
                           "--lambda-y", "1", "--standardize", "--out", "eval-standardized"]),
    ("eval-analyze", [PY, "src/analyze.py", "results/eval-raw/progress.jsonl", "results/eval-standardized/progress.jsonl",
                      "--out", "results/eval-summary.json"]),
]


def main():
    problems = integrity.check_seal(PKG)
    if problems:
        print("\n".join(problems), file=sys.stderr)
        return 2
    rdir = os.path.join(PKG, "results", "receipts")
    os.makedirs(rdir, exist_ok=True)
    progress = os.path.join(PKG, "results", "extension-progress.jsonl")
    for name, cmd in COMMANDS:
        integrity.append_progress(progress, {"step": name, "event": "start", "time": time.strftime("%Y-%m-%dT%H:%M:%S%z"), "cmd": cmd})
        rec = integrity.run_with_receipt(cmd, os.path.join(rdir, f"{name}.json.gz"), cwd=PKG, timeout=5400)
        integrity.append_progress(progress, {"step": name, "event": "end", "time": time.strftime("%Y-%m-%dT%H:%M:%S%z"),
                                             "returncode": rec["returncode"], "timed_out": rec["timed_out"], "seconds": rec["seconds"]})
        print(f"{name}: rc={rec['returncode']} timed_out={rec['timed_out']} {rec['seconds']}s", flush=True)
        if rec["returncode"] != 0:
            sys.stderr.write(rec["stderr"][-3000:])
            return rec["returncode"] if rec["returncode"] is not None else 124
    return 0


if __name__ == "__main__":
    sys.exit(main())
