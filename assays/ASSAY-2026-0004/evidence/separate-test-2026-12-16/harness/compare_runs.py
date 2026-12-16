"""Checks that live runs agree: same scenarios, same outcome, same calls received and run.
Calls are compared as sorted lists: 30 connections at once arrive in a different order each run.

Usage: compare_runs.py RUN.jsonl RUN.jsonl ... Prints one line per disagreement and a summary;
exits 1 when any scenario disagrees.
"""
import json
import sys

runs = [{r["test"]: r for r in map(json.loads, open(p).read().splitlines())} for p in sys.argv[1:]]
keys = ("outcome", "kind", "server_calls", "raw_lines_received")
tests = sorted(set().union(*runs))
bad = 0
for t in tests:
    def norm(v):
        return sorted(v) if isinstance(v, list) else v
    seen = [tuple(json.dumps(norm(r.get(t, {}).get(k)), sort_keys=True) for k in keys) for r in runs]
    if len(set(seen)) != 1:
        bad += 1
        print("DISAGREE", t, [r.get(t, {}).get("outcome") for r in runs])
counts = {}
for r in runs[0].values():
    counts.setdefault(r["kind"], {}).setdefault(r["outcome"], 0)
    counts[r["kind"]][r["outcome"]] += 1
print(f"{len(runs)} runs, {len(tests)} scenarios, {bad} disagree. Run 1 by kind: {json.dumps(counts)}")
sys.exit(1 if bad else 0)
