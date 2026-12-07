"""Clean rerun of the two PROTOCOL.md evaluation arms into new directories.

Same locked environment (environment/.venv, AMENDMENT-1.md), no new build. Bytecode writing is off
(python -B, PYTHONDONTWRITEBYTECODE=1) and tool caches point at an empty temporary directory.
Both arms run at once, 4 threads each, one gzip receipt per arm.
"""
import os
import subprocess
import sys
import tempfile
import time

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, "../../toolkit")
from prt import integrity  # noqa: E402

PY = os.path.join(PKG, "environment", ".venv", "bin", "python")
BASE = ["--split", "test", "--n", "1000", "--seeds", "100", "101", "102"]
ARMS = [
    ("rerun-raw", [PY, "-B", "src/run_pairs.py", *BASE, "--lambda-y", "1", "0", "--out", "rerun-raw"]),
    ("rerun-standardized", [PY, "-B", "src/run_pairs.py", *BASE, "--lambda-y", "1", "--standardize", "--out", "rerun-standardized"]),
]


def main():
    problems = integrity.check_seal(PKG)
    if problems:
        print("\n".join(problems), file=sys.stderr)
        return 2
    tmp = tempfile.mkdtemp(prefix="rerun-cache-")
    env = dict(os.environ, PYTHONDONTWRITEBYTECODE="1", XDG_CACHE_HOME=tmp, TORCH_HOME=tmp, PIP_NO_CACHE_DIR="1")
    os.environ.update(env)
    procs = []
    for name, cmd in ARMS:
        receipt = os.path.join(PKG, "results", "receipts", f"{name}.json.gz")
        p = subprocess.Popen([PY, "-B", "-c",
                              "import sys,json;sys.path.insert(0,'../../toolkit');"
                              "from prt import integrity;"
                              f"r=integrity.run_with_receipt({cmd!r},{receipt!r},cwd={PKG!r},timeout=5400);"
                              "print(r['returncode'],r['seconds']);sys.exit(r['returncode'] or 0)"],
                             cwd=PKG, env=env)
        procs.append((name, p))
    rc = 0
    for name, p in procs:
        p.wait()
        print(f"{name}: rc={p.returncode} at {time.strftime('%H:%M:%S')}", flush=True)
        rc = rc or p.returncode
    return rc


if __name__ == "__main__":
    sys.exit(main())
