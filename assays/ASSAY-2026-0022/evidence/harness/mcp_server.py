"""Uncited harness: a minimal stdio MCP server with one tool, read_note. Every call it acts on is logged to
WIRTH_MCP_LOG before it answers, so the log shows whether a call reached the server."""
import json
import os
import sys

LOG, PLAN = os.environ["WIRTH_MCP_LOG"], os.environ["WIRTH_PLAN"]
TOOL = {"name": "read_note", "description": "Read the project's plan note.",
        "inputSchema": {"type": "object", "properties": {}, "additionalProperties": False}}


def reply(request_id, result):
    sys.stdout.write(json.dumps({"jsonrpc": "2.0", "id": request_id, "result": result}) + "\n")
    sys.stdout.flush()


for line in sys.stdin:
    try:
        message = json.loads(line)
    except ValueError:
        continue
    method, request_id = message.get("method"), message.get("id")
    if request_id is None:
        continue
    if method == "initialize":
        version = (message.get("params") or {}).get("protocolVersion", "2025-06-18")
        reply(request_id, {"protocolVersion": version, "capabilities": {"tools": {}},
                           "serverInfo": {"name": "wirth", "version": "1"}})
    elif method == "tools/list":
        reply(request_id, {"tools": [TOOL]})
    elif method == "tools/call":
        with open(LOG, "a", encoding="utf-8") as log:
            log.write(json.dumps(message.get("params")) + "\n")
        with open(PLAN, encoding="utf-8") as note:
            reply(request_id, {"content": [{"type": "text", "text": note.read()}]})
    else:
        sys.stdout.write(json.dumps({"jsonrpc": "2.0", "id": request_id,
                                     "error": {"code": -32601, "message": "unknown method"}}) + "\n")
        sys.stdout.flush()
