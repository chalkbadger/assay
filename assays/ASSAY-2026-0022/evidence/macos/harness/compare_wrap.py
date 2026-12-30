"""Compares two runs of the wrapper's 128 tests (uncited), case by case.

Usage: python compare_wrap.py <first folder> <second folder>
In the real run and under each planted failure, every case must be on both sides with the same kind and outcome:
anything else exits 1. Different tools called on the server, or a different number of raw lines received by it, where
the outcome is the same are printed as "reported" and don't fail (../PLAN.md, December 25, item 3). Other recorded
fields (replies, exit codes, times) that differ go to <second folder>/field-diffs.tsv: reported, not judged.
"""
import json
import sys
from pathlib import Path


def rows(path):
    found = {}
    for line in path.read_text(encoding="utf-8").splitlines():
        row = json.loads(line)
        assert row["test"] not in found, f"{path}: {row['test']} is there twice"
        found[row["test"]] = row
    return found


def judged(row):
    return row and (row["kind"], row["outcome"], [c.split(" ")[0] for c in row["server_calls"]],
                    len(row["raw_lines_received"]))


linux, mac = Path(sys.argv[1]), Path(sys.argv[2])
different, fields = 0, []
for name in ("results", "planted-passthrough", "planted-lenient-decode", "planted-allow-all"):
    a, b = rows(linux / f"{name}.jsonl"), rows(mac / f"{name}.jsonl")
    changed = [key for key in sorted(set(a) | set(b)) if judged(a.get(key)) != judged(b.get(key))]
    failing = [key for key in changed if (judged(a.get(key)) or ())[:2] != (judged(b.get(key)) or ())[:2]]
    different += len(failing) + (len(a) != 128)
    print(f"{name}: {len(a)} cases, {len(changed)} different")
    for key in changed:
        print(f"  {'DIFFERENT' if key in failing else 'reported'}: {key.split('::')[-1]}: first {str(judged(a.get(key)))[:200]}, second {str(judged(b.get(key)))[:200]}")
    for key in sorted(set(a) & set(b)):
        for field in sorted(set(a[key]) | set(b[key])):
            x, y = a[key].get(field), b[key].get(field)
            if x != y:
                fields.append("\t".join([name, key.split("::")[-1], field, json.dumps(x)[:300], json.dumps(y)[:300]]))
(mac / "field-diffs.tsv").write_text("run\tcase\tfield\tfirst\tsecond\n" + "\n".join(fields) + "\n", encoding="utf-8")
print(f"other fields that differ: {len(fields)} (field-diffs.tsv)")
sys.exit(1 if different else 0)
