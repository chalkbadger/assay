"""Build each run's judged rows from its first pass and a rerun of some modes (plan.md, change log).

Usage: python -I assemble.py FIRST.jsonl RERUN.jsonl OUT.jsonl SUPERSEDED.jsonl
Every (account, mode) that RERUN completed replaces the same (account, mode) in FIRST. A mode whose
only rerun row is an error (it didn't start) is not replaced, and its error row is not used. The
replaced rows are kept, unjudged, in SUPERSEDED. Rows are copied byte for byte. Refuses to overwrite
either output.
"""
import json
import os
import sys


def main(first, rerun, out, superseded):
    for p in (out, superseded):
        if os.path.exists(p):
            raise SystemExit(f"{p} exists")
    rerun_lines = [x for x in open(rerun) if x.strip() and json.loads(x).get("kind") != "error"]
    redone = {(json.loads(x)["account"], json.loads(x)["mode"]) for x in rerun_lines}
    kept, old = [], []
    for x in open(first):
        if not x.strip():
            continue
        r = json.loads(x)
        (old if (r["account"], r["mode"]) in redone else kept).append(x)
    with open(out, "w") as f:
        f.writelines(kept + rerun_lines)
    with open(superseded, "w") as f:
        f.writelines(old)
    print(f"{out}: {len(kept)} rows kept from {first}, {len(rerun_lines)} from {rerun}; "
          f"{superseded}: {len(old)} rows replaced ({len(redone)} modes: {sorted(m for _, m in redone)})")


if __name__ == "__main__":
    main(*sys.argv[1:5])
