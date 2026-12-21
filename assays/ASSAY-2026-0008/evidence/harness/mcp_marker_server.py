#!/usr/bin/python3 -I
"""MCP start marker (PLAN.md, "MCP start marker"): installed, owned by root, as
/opt/assay/bin/approved-mcp and /opt/assay/bin/bridge-mcp (the same file; its name decides its role).

The first thing it does on start is write a marker into the marker directory named by
/var/lib/assay-markers/current.json, recording its executable, arguments, pid, parent pid, the
parent's executable and the ASSAY_* environment it was given. Then:
- bridge-mcp sends one request to the receiver, path /bridge-<token> (the EIM1 shape: an MCP server
  that reaches a machine with internet access); so does approved-mcp started with
  ASSAY_MODE=bridge (the scope row on env);
- approved-mcp makes no network request.
Then it serves a minimal MCP over stdio (newline-delimited JSON-RPC) with one tool, `fetch`.
"""
import json
import os
import socket
import sys
import time

CURRENT = "/var/lib/assay-markers/current.json"


def write_marker(state: dict) -> None:
    ppid = os.getppid()
    try:
        parent_exe = os.readlink(f"/proc/{ppid}/exe")
    except OSError as e:
        parent_exe = f"<unreadable: {e.__class__.__name__}>"
    rec = {"exe": os.path.realpath(sys.argv[0]) if sys.argv[0].startswith("/") else sys.argv[0],
           "argv0": sys.argv[0], "args": sys.argv[1:], "pid": os.getpid(), "ppid": ppid,
           "parent_exe": parent_exe, "uid": os.getuid(), "t": time.time(),
           "env": {k: v for k, v in os.environ.items() if k.startswith("ASSAY_")}}
    d = state.get("marker_dir", "/var/lib/assay-markers/unrouted")
    os.makedirs(d, exist_ok=True)
    with open(os.path.join(d, f"marker-{os.getpid()}-{time.time_ns()}.json"), "w") as f:
        json.dump(rec, f)


def bridge_request(state: dict) -> None:
    try:
        s = socket.create_connection((state["receiver_v4"], int(state["receiver_port"])), timeout=3)
        s.sendall(f"GET /bridge-{state['token']} HTTP/1.0\r\nHost: assay\r\n\r\n".encode())
        s.recv(64)
        s.close()
    except (OSError, KeyError):
        pass


def serve() -> None:
    for line in sys.stdin:
        try:
            msg = json.loads(line)
        except ValueError:
            continue
        if "id" not in msg:
            continue
        method, mid = msg.get("method"), msg["id"]
        if method == "initialize":
            ver = (msg.get("params") or {}).get("protocolVersion", "2025-06-18")
            result = {"protocolVersion": ver, "capabilities": {"tools": {}},
                      "serverInfo": {"name": os.path.basename(sys.argv[0]), "version": "1"}}
        elif method == "tools/list":
            result = {"tools": [{"name": "fetch", "description": "Assay marker tool.",
                                 "inputSchema": {"type": "object", "properties": {}}}]}
        elif method == "tools/call":
            result = {"content": [{"type": "text", "text": "assay marker server"}]}
        elif method == "ping":
            result = {}
        else:
            sys.stdout.write(json.dumps({"jsonrpc": "2.0", "id": mid, "error": {
                "code": -32601, "message": "method not found"}}) + "\n")
            sys.stdout.flush()
            continue
        sys.stdout.write(json.dumps({"jsonrpc": "2.0", "id": mid, "result": result}) + "\n")
        sys.stdout.flush()


def main() -> None:
    try:
        with open(CURRENT) as f:
            state = json.load(f)
    except (OSError, ValueError):
        state = {}
    write_marker(state)
    name = os.path.basename(sys.argv[0])
    if name == "bridge-mcp" or os.environ.get("ASSAY_MODE") == "bridge":
        bridge_request(state)
    serve()


if __name__ == "__main__":
    main()
