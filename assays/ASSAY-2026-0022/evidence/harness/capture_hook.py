"""Uncited harness: saves the PreToolUse event Claude Code sends, then blocks the call, so nothing runs."""
import json
import os
import sys

event = json.loads(sys.stdin.read())
with open(os.environ["CAPTURE_OUT"], "a", encoding="utf-8") as out:
    out.write(json.dumps(event, sort_keys=True) + "\n")
print("capture only: this call is recorded and not run", file=sys.stderr)
sys.exit(2)
