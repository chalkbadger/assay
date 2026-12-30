"""Points a copy of ASSAY-2026-0001's tests at another Deadstop version (uncited). No other line changes.

Usage: python wrap_pins.py <copy of evidence/> <tag> <commit> [macos]
The tests pin v0.1.4. `macos` also finds the server's processes with pgrep, because macOS has no /proc.
"""
import sys
from pathlib import Path

folder, tag, sha = Path(sys.argv[1]), sys.argv[2], sys.argv[3]
OLD = "d36510fa943b75ba49fa8f7fc5aa499977c1a9b1"
changes = {
    "tests/conftest.py": [(f'TAG, SHA = "v0.1.4", "{OLD}"', f'TAG, SHA = "{tag}", "{sha}"'),
                          ('(TAG, SHA, "0.1.4")', f'(TAG, SHA, "{tag[1:]}")')],
    "harness/verify_results.py": [(f'row["sha"] == "{OLD}"', f'row["sha"] == "{sha}"'),
                                  ('row["tag"] == "v0.1.4" and row["installed_version"] == "0.1.4"',
                                   f'row["tag"] == "{tag}" and row["installed_version"] == "{tag[1:]}"')],
}
if sys.argv[4:] == ["macos"]:
    changes["tests/conftest.py"].append((
        'Path(f"/proc/{pid}/task/{pid}/children").read_text().split()',
        'subprocess.run(["/usr/bin/pgrep", "-P", str(pid)], capture_output=True, text=True).stdout.split()'))
for name, pairs in changes.items():
    text = (folder / name).read_text(encoding="utf-8")
    for old, new in pairs:
        if text.count(old) != 1:
            sys.exit(f"{name}: {old!r} is there {text.count(old)} times, not once")
        text = text.replace(old, new)
    (folder / name).write_text(text, encoding="utf-8")
