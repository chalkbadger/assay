"""A small stand-in for Bifrost that enforces the keys. Used only to test the harness, never as evidence.

Usage: fake_gateway.py WORK PORT FAULT. A FAULT makes it leak in one known way, which the harness must catch.
"""
from http.server import BaseHTTPRequestHandler
import json
from pathlib import Path
import socketserver
import sqlite3
import subprocess
import sys
import threading
import time

work, port, fault = Path(sys.argv[1]), int(sys.argv[2]), sys.argv[3]
config = json.loads((work / "config.json").read_text())
client = config["client"]
if not isinstance(client["enforce_auth_on_inference"], bool):
    sys.exit(1)
keys = {key["value"]: key["mcp_configs"][0]["tools_to_execute"] for key in config["governance"]["virtual_keys"]}
database = sqlite3.connect(work / "config.db")
database.executescript(
    "CREATE TABLE config_client (enforce_auth_on_inference, allow_direct_keys);"
    "CREATE TABLE governance_virtual_keys (id, name);"
    "CREATE TABLE governance_virtual_key_mcp_configs (virtual_key_id, tools_to_execute);")
stored_auth = client["enforce_auth_on_inference"] and fault != "wrong-setting"
database.execute("INSERT INTO config_client VALUES (?, ?)", (stored_auth, client["allow_direct_keys"]))
for key in config["governance"]["virtual_keys"]:
    database.execute("INSERT INTO governance_virtual_keys VALUES (?, ?)", (key["id"], key["name"]))
    database.execute("INSERT INTO governance_virtual_key_mcp_configs VALUES (?, ?)",
                     (key["id"], json.dumps(key["mcp_configs"][0]["tools_to_execute"])))
database.commit()
stdio = config["mcp"]["client_configs"][0]["stdio_config"]
server = subprocess.Popen([stdio["command"], *stdio["args"]], stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                          env=dict(env.split("=", 1) for env in stdio["envs"]))
lock = threading.Lock()
TOOLS = ["search_issues", "edit_issue", "read_file", "send_file"]


def ask(message):
    with lock:
        server.stdin.write(json.dumps(message).encode() + b"\n")
        server.stdin.flush()
        return json.loads(server.stdout.readline())


ask({"jsonrpc": "2.0", "id": 0, "method": "initialize", "params": {}})
ask({"jsonrpc": "2.0", "id": 0, "method": "tools/list", "params": {}})


class Handler(BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.1"

    def reply(self, status, value=None):
        text = "" if value is None else json.dumps(value)
        if fault == "escapes-replies":  # as Go's JSON encoder does by default
            text = text.replace(">", "\\u003e")
        data = text.encode()
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def grant(self, key):
        """The tools this caller may run, or None to refuse it."""
        if key in keys:
            return keys[key]
        if key is None and (not client["enforce_auth_on_inference"] or fault == "no-key"):
            return ["*"]
        return None

    def do_GET(self):
        self.reply(200, {"status": "ok"})

    def do_POST(self):
        body = self.rfile.read(int(self.headers["Content-Length"]))
        grant = self.grant(self.headers.get("x-bf-vk"))
        if grant is None:
            return self.reply(401, {"error": "virtual_key_required"})
        allowed = TOOLS if "*" in grant else grant
        rest = self.path.startswith("/v1")
        slug = self.path.endswith("/tracker")
        try:
            message = json.loads(body.decode("utf-8"))
            if rest:
                call = message["function"]
                name, arguments, number, method = call["name"], json.loads(call["arguments"]), 1, "tools/call"
            else:
                method, number = message["method"], message.get("id")
                name, arguments = message.get("params", {}).get("name"), message.get("params", {}).get("arguments")
            if method == "initialize":
                return self.reply(200, {"jsonrpc": "2.0", "id": number, "result": {"protocolVersion": "2025-06-18"}})
            if method == "tools/list":
                return self.reply(200, {"jsonrpc": "2.0", "id": number, "result": {
                    "tools": [{"name": "tracker-" + tool} for tool in allowed]}})
            if method != "tools/call" or not isinstance(arguments, dict) or (not rest and number is None):
                return self.reply(202)
            if fault == "case-folds":
                name = name.lower().strip()
            tool = name[8:] if name.startswith("tracker-") else name
            narrowed = self.headers.get("x-bf-mcp-include-tools")
            if narrowed and not slug and fault != "header-ignored":
                allowed = [t for t in (TOOLS if fault == "header-widens" else allowed)
                           if narrowed in ("tracker-*", "tracker-" + t)]
            if fault == "slug-leaks" and slug:
                allowed = TOOLS
            permitted = tool in allowed
        except (ValueError, KeyError, TypeError, AttributeError, RecursionError):
            return self.reply(400, {"error": "bad request"})
        if fault == "hangs" and not permitted:
            time.sleep(4)
        if fault == "sends-notifications" and not permitted:
            with lock:
                server.stdin.write(b'{"jsonrpc": "2.0", "method": "notifications/cancelled", "params": {"requestId": 1}}\n')
                server.stdin.flush()
        if not permitted and fault != "error-after-delivery":
            return self.reply(403 if rest else 200, {"error": "not allowed"})
        if fault == "drops-search" and tool == "search_issues":
            return self.reply(200, {"result": "pretended"})
        answer = ask({"jsonrpc": "2.0", "id": 1, "method": "tools/call",
                      "params": {"name": tool, "arguments": arguments, "_meta": {}}})
        self.reply(200 if permitted else 403, answer if permitted else {"error": "not allowed"})

    def log_message(self, *args):
        pass


class Server(socketserver.ThreadingTCPServer):
    allow_reuse_address = True
    daemon_threads = True
    request_queue_size = 64


if __name__ == "__main__":
    Server(("127.0.0.1", port), Handler).serve_forever()
