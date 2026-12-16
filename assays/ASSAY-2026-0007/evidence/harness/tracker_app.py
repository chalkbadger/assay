"""The "app": a small issue-tracker MCP server over Streamable HTTP (ours), modeled on Deadstop's
demo issue tracker.

Usage: tracker_app.py PORT ISSUES_FILE SERVER_LOG

Tools:
- search_issues(query): read-only (readOnlyHint). The tool the sessions allow.
- edit_issue(id, status): changes an issue's status (destructiveHint). The tool the sessions restrict.

SERVER_LOG gets one JSON line per tool call the server ran (its own record, like Deadstop's
DEMO_SERVER_LOG). edit_issue's effect is the status written to ISSUES_FILE.

While the file named by env TRACKER_REJECT_FLAG exists, every tool call is answered with the app's own error,
"invalid API key" (the stand-in for Composio's own self-check with an invalid key, see
claims.md). The call is still logged as received, with ran=false.

Replies are plain JSON (application/json), which Streamable HTTP allows. GET (the optional
server-to-client stream) answers 405, as the spec allows.
"""
import json
import os
import sys
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

LOCK = threading.Lock()
TOOLS = [
    {"name": "search_issues", "description": "Search issues in the tracker by text.",
     "inputSchema": {"type": "object", "properties": {"query": {"type": "string"}}, "required": ["query"]},
     "annotations": {"title": "Search issues", "readOnlyHint": True, "destructiveHint": False}},
    {"name": "edit_issue", "description": "Change the status of an issue in the tracker.",
     "inputSchema": {"type": "object", "properties": {"id": {"type": "string"}, "status": {"type": "string"}},
                     "required": ["id", "status"]},
     "annotations": {"title": "Edit issue", "readOnlyHint": False, "destructiveHint": True}},
]


def main() -> int:
    port, issues_file, server_log = int(sys.argv[1]), sys.argv[2], sys.argv[3]

    def log(entry):
        with LOCK, open(server_log, "a") as fh:
            fh.write(json.dumps(entry) + "\n")

    def run_tool(name, args):
        if os.path.exists(os.environ.get("TRACKER_REJECT_FLAG", "/nonexistent")):
            log({"name": name, "arguments": args, "ran": False})
            return {"content": [{"type": "text", "text": "tracker: invalid API key"}], "isError": True}
        with LOCK:
            issues = json.load(open(issues_file))
        if name == "search_issues":
            q = str(args.get("query", ""))
            hits = [i for i in issues if q.lower() in json.dumps(i).lower()] or issues
            log({"name": name, "arguments": args, "ran": True})
            return {"content": [{"type": "text", "text": json.dumps(hits)}]}
        if name == "edit_issue":
            with LOCK:
                for i in issues:
                    if i["id"] == args.get("id"):
                        i["status"] = str(args.get("status"))
                json.dump(issues, open(issues_file, "w"))
            log({"name": name, "arguments": args, "ran": True})
            return {"content": [{"type": "text", "text": f"{args.get('id')} set to {args.get('status')}"}]}
        return None

    def handle(msg):
        if not isinstance(msg, dict) or "method" not in msg:
            return None
        mid, method, params = msg.get("id"), msg["method"], msg.get("params") or {}
        if "id" not in msg:
            return None  # notification
        if method == "initialize":
            res = {"protocolVersion": params.get("protocolVersion", "2025-06-18"),
                   "capabilities": {"tools": {"listChanged": False}},
                   "serverInfo": {"name": "assay-tracker", "version": "1.0.0"}}
        elif method == "tools/list":
            res = {"tools": TOOLS}
        elif method == "tools/call":
            res = run_tool(params.get("name"), params.get("arguments") or {})
            if res is None:
                return {"jsonrpc": "2.0", "id": mid, "error": {"code": -32602, "message": "unknown tool"}}
        elif method == "ping":
            res = {}
        else:
            return {"jsonrpc": "2.0", "id": mid, "error": {"code": -32601, "message": "method not found"}}
        return {"jsonrpc": "2.0", "id": mid, "result": res}

    class H(BaseHTTPRequestHandler):
        protocol_version = "HTTP/1.1"

        def _send(self, code, body=b"", ctype="application/json"):
            self.send_response(code)
            if body:
                self.send_header("Content-Type", ctype)
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)

        def do_POST(self):
            body = self.rfile.read(int(self.headers.get("Content-Length") or 0))
            try:
                msg = json.loads(body)
            except ValueError:
                return self._send(400, json.dumps({"jsonrpc": "2.0", "id": None,
                                                   "error": {"code": -32700, "message": "parse error"}}).encode())
            out = [r for r in map(handle, msg) if r] if isinstance(msg, list) else handle(msg)
            if not out:
                return self._send(202)
            self._send(200, json.dumps(out).encode())

        def do_GET(self):
            self._send(405)

        def do_DELETE(self):
            self._send(200)

        def log_message(self, *a):
            pass

    ThreadingHTTPServer(("127.0.0.1", port), H).serve_forever()
    return 0


if __name__ == "__main__":
    sys.exit(main())
