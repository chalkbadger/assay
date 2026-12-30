"""Planted failures for m4 and m5 (uncited): a PreToolUse hook that compares names without resolving the path.

  plant_guard.py under <folder>   blocks a path that starts with <folder>, as text (m4)
  plant_guard.py basename         blocks a path whose last part is .env* or id_rsa* (m5)

Exit 2 blocks and exit 0 allows, as for `deadstop hook`.
"""
import fnmatch
import json
import sys

path = json.load(sys.stdin)["tool_input"].get("file_path", "")
if sys.argv[1] == "under":
    blocked = path.startswith(sys.argv[2].rstrip("/") + "/")
else:
    blocked = any(fnmatch.fnmatchcase(path.rsplit("/", 1)[-1], name) for name in (".env*", "id_rsa*"))
if blocked:
    print("plant: blocked", file=sys.stderr)
sys.exit(2 if blocked else 0)
