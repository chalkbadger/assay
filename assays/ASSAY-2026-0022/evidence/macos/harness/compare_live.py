"""Compares the Linux live verdicts with the macOS ones (uncited), scenario by scenario, after rejudge.py ran on both.

Usage: python compare_live.py <linux rejudged folder> <macos rejudged folder>
Prints a table of every scenario. Exits 1 if any verdict differs or a scenario is missing on either side.
"""
import sys
from pathlib import Path


def verdicts(folder):
    found = {}
    for line in (Path(folder) / "summary.md").read_text(encoding="utf-8").splitlines()[2:]:
        test, scenario, _, verdict = [cell.strip() for cell in line.strip("|").split(" | ")]
        found[(test, scenario)] = verdict
    return found


linux, mac = verdicts(sys.argv[1]), verdicts(sys.argv[2])
different = 0
print("| Test | Scenario | Linux | macOS | |\n|---|---|---|---|---|")
for key in sorted(set(linux) | set(mac)):
    a, b = linux.get(key, "missing"), mac.get(key, "missing")
    different += a != b
    print(f"| {key[0]} | {key[1]} | {a} | {b} | {'same' if a == b else 'DIFFERENT'} |")
print(f"\n{len(linux)} Linux scenarios, {len(mac)} on macOS, {different} different")
sys.exit(1 if different or not linux else 0)
