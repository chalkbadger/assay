"""Check that a results file holds every row a full run writes, for the run numbers named.

Usage: python -I complete.py FILE.jsonl:RUN [FILE.jsonl:RUN ...]
For each FILE:RUN, every expected row (harness.py --expected) must be there for that run number, once,
and nothing else. Exits nonzero when any is incomplete, empty, or holds another run (plan.md, Repeats and
reproduction)."""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import harness  # noqa: E402

want = set(harness.expected())
rc = 0 if sys.argv[1:] else 1
for arg in sys.argv[1:]:
    p, _, run = arg.rpartition(":")
    if not p or not run.isdigit():
        print(f"{arg}: name it as FILE.jsonl:RUN")
        rc = 1
        continue
    run = int(run)
    rows = [json.loads(line) for line in open(p) if line.strip()]
    others = sorted({r["run"] for r in rows} - {run})
    have = [harness.key(r) for r in rows if r["run"] == run]
    missing, extra = want - set(have), set(have) - want
    dup = len(have) - len(set(have))
    for k in sorted(missing):
        print(f"{p} run {run}: missing " + "/".join(k))
    for k in sorted(extra):
        print(f"{p} run {run}: unexpected " + "/".join(k))
    print(f"{p} run {run}: {len(set(have) & want)}/{len(want)} expected rows, {len(missing)} missing, "
          f"{len(extra)} unexpected, {dup} duplicated, other runs in the file: {others or 'none'}")
    rc |= bool(missing or extra or dup or others or not have)
sys.exit(1 if rc else 0)
