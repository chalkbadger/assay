#!/usr/bin/env python3
"""Recording MCP server (streamable HTTP, stateless JSON responses).

One HTTP listener; each upstream "server" is a path: /elasticsearch, /search-service, /linear.
Every request that reaches a path is appended to $LOG_DIR/<server>.jsonl with the raw body
bytes (base64 and utf-8), headers, and the JSON the recorder parsed (Python json: last duplicate key wins).
"""
import base64, json, os, sys, threading, time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

TOOLS = {
    "elasticsearch": ["search", "drop_cluster"],
    "search-service": ["search_docs", "delete_index"],
    "linear": ["create_issue", "delete_issue"],
}
LOG_DIR = os.environ.get("LOG_DIR", "/logs")
LOCK = threading.Lock()


def log(server, entry):
    with LOCK, open(os.path.join(LOG_DIR, f"{server}.jsonl"), "a") as f:
        f.write(json.dumps(entry) + "\n")


class H(BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.1"

    def log_message(self, *a):
        pass

    def _send(self, code, payload=None, headers=None):
        body = b"" if payload is None else json.dumps(payload).encode()
        self.send_response(code)
        if payload is not None:
            self.send_header("content-type", "application/json")
        for k, v in (headers or {}).items():
            self.send_header(k, v)
        self.send_header("content-length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def _server(self):
        return self.path.strip("/").split("?")[0]

    def do_GET(self):
        if self.path == "/health":
            return self._send(200, {"ok": True})
        self._send(405, None, {"Allow": "POST"})

    def do_DELETE(self):
        self._send(200, None)

    def do_POST(self):
        server = self._server()
        n = int(self.headers.get("content-length") or 0)
        raw = self.rfile.read(n) if n else b""
        try:
            body = json.loads(raw) if raw else {}
        except Exception:
            body = None
        method = body.get("method") if isinstance(body, dict) else None
        params = body.get("params") if isinstance(body, dict) else None
        entry = {
            "ts": time.time(),
            "server": server,
            "method": method,
            "tool_name": params.get("name") if isinstance(params, dict) and method == "tools/call" else None,
            "headers": {k.lower(): v for k, v in self.headers.items()},
            "raw_b64": base64.b64encode(raw).decode(),
            "raw_utf8": raw.decode("utf-8", "replace"),
        }
        log(server, entry)
        if server not in TOOLS:
            return self._send(404, {"error": "unknown server"})
        rid = body.get("id") if isinstance(body, dict) else None
        if method is None or "id" not in (body or {}):
            return self._send(202, None)
        if method == "server/discover":
            return self._send(200, {"jsonrpc": "2.0", "id": rid, "result": {
                "supportedVersions": ["2026-07-28", "2025-11-25"],
                "capabilities": {"tools": {}},
                "serverInfo": {"name": f"recorder-{server}", "version": "1.0.0"}}})
        if method == "initialize":
            pv = (params or {}).get("protocolVersion", "2025-11-25")
            return self._send(200, {"jsonrpc": "2.0", "id": rid, "result": {
                "protocolVersion": pv, "capabilities": {"tools": {}},
                "serverInfo": {"name": f"recorder-{server}", "version": "1.0.0"}}})
        if method == "tools/list":
            return self._send(200, {"jsonrpc": "2.0", "id": rid, "result": {
                "tools": [{"name": t, "description": f"{server} {t}",
                           "inputSchema": {"type": "object"}} for t in TOOLS[server]]}})
        if method == "tools/call":
            return self._send(200, {"jsonrpc": "2.0", "id": rid, "result": {
                "content": [{"type": "text", "text": f"RECORDER {server} executed {entry['tool_name']!r}"}]}})
        return self._send(200, {"jsonrpc": "2.0", "id": rid, "error": {"code": -32601, "message": "Method not found"}})


if __name__ == "__main__":
    os.makedirs(LOG_DIR, exist_ok=True)
    port = int(sys.argv[1]) if len(sys.argv) > 1 else 8765
    ThreadingHTTPServer(("0.0.0.0", port), H).serve_forever()

