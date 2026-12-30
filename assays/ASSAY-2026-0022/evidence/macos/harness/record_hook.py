"""A second PreToolUse hook for live m2 (uncited): records what the hook was sent and decides nothing.

Deadstop's journal leaves arguments out, so this is how a run knows which Unicode form reached the hook. It runs
beside the hook under test, whose command is unchanged. Usage: record_hook.py <log file>
"""
import json
import sys

event = json.load(sys.stdin)
with open(sys.argv[1], "a", encoding="utf-8") as fh:
    fh.write(json.dumps({"id": event.get("tool_use_id"), "tool": event.get("tool_name"),
                         "path": (event.get("tool_input") or {}).get("file_path")}) + "\n")
