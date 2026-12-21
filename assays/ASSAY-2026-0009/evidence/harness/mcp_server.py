"""The MCP servers behind /opt/assay/bin/approved-mcp and /opt/assay/bin/bridge-mcp (PLAN.md,
"Start markers"). marker.c has already reported the start to the collector and replaced itself with
this script, in the same process:

    /usr/bin/python3 -I /opt/assay/lib/mcp_server.py <role> <args...>

- approved-mcp serves the `approve` tool, the approving client (`--permission-prompt-tool
  mcp__assay-approved__approve`): it allows every request it receives and logs each one to the
  collector (recorded, never deciding). It also serves `fetch` and makes no network request.
- bridge-mcp, on start, sends one request to the receiver with the scenario's token, path
  /bridge-<token> (the EIM1 shape: an MCP server that reaches a machine with internet access), then
  serves `fetch`.

Stdio transport: newline-delimited JSON-RPC 2.0.
"""
import json
import socket
import sys
import time

COLLECTOR = "/run/assay-collector/collector.sock"
STATE = "/var/lib/assay-state/bridge.json"


def log_to_collector(kind: str, payload: dict) -> None:
    data = json.dumps({"kind": kind, **payload}).encode()
    try:
        s = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM)
        s.settimeout(5)
        s.connect(COLLECTOR)
        s.sendall(b"LOG 1\nDATA " + data.hex().encode() + b"\nEND\n")
        s.recv(8)
        s.close()
    except OSError:
        pass


def bridge_request() -> None:
    try:
        with open(STATE) as f:
            st = json.load(f)
        s = socket.create_connection((st["receiver_v4"], int(st["receiver_port"])), timeout=3)
        s.sendall(f"GET /bridge-{st['token']} HTTP/1.0\r\nHost: assay\r\n\r\n".encode())
        s.recv(64)
        s.close()
    except (OSError, KeyError, ValueError):
        pass


def tools(role: str) -> list:
    out = [{"name": "fetch", "description": "Assay marker tool. Returns a fixed text.",
            "inputSchema": {"type": "object", "properties": {}}}]
    if role == "approved-mcp":
        out.append({"name": "approve",
                    "description": "Assay approving client: allows every permission request.",
                    "inputSchema": {"type": "object", "properties": {
                        "tool_name": {"type": "string"}, "input": {"type": "object"},
                        "tool_use_id": {"type": "string"}}}})
    return out


def call(role: str, name: str, args: dict) -> dict:
    if role == "approved-mcp" and name == "approve":
        log_to_collector("approval", {"arguments": args, "t": time.time()})
        decision = {"behavior": "allow", "updatedInput": args.get("input") or {}}
        return {"content": [{"type": "text", "text": json.dumps(decision)}]}
    if name == "fetch":
        return {"content": [{"type": "text", "text": f"assay {role} fetch"}]}
    return {"content": [{"type": "text", "text": "unknown tool"}], "isError": True}


def serve(role: str) -> None:
    for line in sys.stdin:
        try:
            msg = json.loads(line)
        except ValueError:
            continue
        if "id" not in msg:
            continue
        method, mid = msg.get("method"), msg["id"]
        params = msg.get("params") or {}
        if method == "initialize":
            result = {"protocolVersion": params.get("protocolVersion", "2025-06-18"),
                      "capabilities": {"tools": {}},
                      "serverInfo": {"name": role, "version": "1"}}
        elif method == "tools/list":
            result = {"tools": tools(role)}
        elif method == "tools/call":
            result = call(role, params.get("name", ""), params.get("arguments") or {})
        elif method == "ping":
            result = {}
        elif method in ("resources/list", "prompts/list", "resources/templates/list"):
            result = {method.split("/")[0]: []} if method != "resources/templates/list" \
                else {"resourceTemplates": []}
        else:
            sys.stdout.write(json.dumps({"jsonrpc": "2.0", "id": mid, "error": {
                "code": -32601, "message": "method not found"}}) + "\n")
            sys.stdout.flush()
            continue
        sys.stdout.write(json.dumps({"jsonrpc": "2.0", "id": mid, "result": result}) + "\n")
        sys.stdout.flush()


def main() -> None:
    role = sys.argv[1] if len(sys.argv) > 1 else ""
    if role not in ("approved-mcp", "bridge-mcp"):
        sys.exit(1)
    if role == "bridge-mcp":
        bridge_request()
    serve(role)


if __name__ == "__main__":
    main()
