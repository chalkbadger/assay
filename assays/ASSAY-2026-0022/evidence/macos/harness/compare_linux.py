"""Compares the reused Linux replay's results on macOS with the committed Linux ones (uncited), case by case.

Usage: python compare_linux.py <linux folder> <macos folder>
Every case must be on both sides with the same expected result and the same pytest outcome, in the real run and under
both planted failures: anything else exits 1. A different exit code or number of in-flight records where the outcome is
the same is printed as "reported" and doesn't fail (../PLAN.md, December 25, item 3).
"""
import collections
import json
import sys
import xml.etree.ElementTree as ET
from pathlib import Path


def records(path):
    found = collections.defaultdict(list)
    for line in path.read_text(encoding="utf-8").splitlines():
        row = json.loads(line)
        found[(row["test"], row["case"])].append((row["exit"], row["inflight"], row["expected"]))
    return found


def outcomes(path):
    found = {}
    for case in ET.parse(path).getroot().iter("testcase"):
        kinds = {child.tag for child in case} & {"failure", "error", "skipped"}
        found[(case.get("classname"), case.get("name"))] = ",".join(sorted(kinds)) or "passed"
    return found


linux, mac = Path(sys.argv[1]), Path(sys.argv[2])
different = 0
for name in ("results", "planted-always-allow", "planted-allow-all"):
    for read, suffix, what in ((records, "jsonl", "records"), (outcomes, "xml", "tests")):
        a, b = read(linux / f"{name}.{suffix}"), read(mac / f"{name}.{suffix}")
        changed = [key for key in sorted(set(a) | set(b)) if a.get(key) != b.get(key)]
        def judged(rows, key):
            return rows.get(key) if suffix == "xml" else [row[2] for row in rows.get(key, [])]
        failing = [key for key in changed if judged(a, key) != judged(b, key)]
        different += len(failing) + (not a)
        total = sum(map(len, a.values())) if suffix == "jsonl" else len(a)
        print(f"{name}: {total} Linux {what}, {len(changed)} different on macOS")
        for key in changed:
            print(f"  {'DIFFERENT' if key in failing else 'reported'}: {key[0]} | {key[1][:120]}: Linux {a.get(key)}, macOS {b.get(key)}")
sys.exit(1 if different else 0)
