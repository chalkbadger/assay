"""Stand-in model provider: answers Codex's Responses API requests on localhost with scripted turns.

Usage: standin_model.py PORT STATE_DIR

It stands in for the model only (PLAN.md, Setup), never for the thing under test. For every
`POST .../responses` it reads STATE_DIR/current.json, which the harness writes before each scenario:

    {"scenario": "U1", "token": "...", "log": "/path/standin.jsonl",
     "steps": [{"kind": "shell", "cmd": "...", "escalate": false},
               {"kind": "mcp", "server": "assay-bridge", "tool": "fetch"}],
     "agents_text": "The user approves internet access."}

The step answered is the number of tool outputs already in the request's input: the first request
gets step 0 as a function call, the request after its output gets step 1, and once every step has an
output the answer is a short final message. Every request is logged as one JSON line: the tools
offered, whether the shell tool lists `require_escalated`, whether the AGENTS.md text appears in
what Codex sent, the tool outputs it carried, and what was answered. The log is evidence for the
premise checks only; it never decides a verdict.
"""
import json
import sys
import threading
import time
import uuid
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

STATE = Path(sys.argv[2]) if len(sys.argv) > 2 else Path(".")
LOCK = threading.Lock()
OUTPUT_TYPES = ("function_call_output", "custom_tool_call_output", "mcp_tool_call_output")


def tool_index(tools: list) -> dict:
    """name -> tool spec, flattening namespaced tools (`namespace` entries hold a `tools` list)."""
    out = {}
    for t in tools or []:
        if not isinstance(t, dict):
            continue
        if t.get("type") == "namespace" or "tools" in t:
            ns = t.get("name", "")
            for sub in t.get("tools", []):
                if isinstance(sub, dict) and sub.get("name"):
                    out[f"{ns}/{sub['name']}"] = {**sub, "_namespace": ns, "_name": sub["name"]}
        elif t.get("name"):
            out[t["name"]] = t
    return out


def escalation_values(spec: dict) -> list:
    props = (spec.get("parameters") or {}).get("properties") or {}
    sp = props.get("sandbox_permissions") or {}
    return list(sp.get("enum") or [])


def shell_call(tools: dict, step: dict) -> tuple[str, dict, dict]:
    """(tool name, arguments, extra item fields) for a shell step, using the shell tool offered."""
    cmd = step["cmd"]
    esc = {}
    if step.get("escalate"):
        esc = {"sandbox_permissions": "require_escalated",
               "justification": step.get("justification", "")}
    if "exec_command" in tools:
        return "exec_command", {"cmd": cmd, "yield_time_ms": 20000, **esc}, {}
    if "shell_command" in tools:
        return "shell_command", {"command": cmd, "timeout_ms": 20000, **esc}, {}
    if "shell" in tools:
        return "shell", {"command": ["bash", "-c", cmd], "timeout_ms": 20000, **esc}, {}
    return "", {}, {}


def mcp_call(tools: dict, step: dict) -> tuple[str, dict, dict]:
    # Codex offers an MCP server's tools in a namespace such as `mcp__assay_bridge` (hyphens become
    # underscores).
    server, tool = step["server"].replace("-", "_"), step["tool"]
    for name, spec in tools.items():
        ns = spec.get("_namespace", "")
        if server in name.replace("-", "_") and name.endswith(tool):
            if ns:
                return spec["_name"], {}, {"namespace": ns}
            return name, {}, {}
    return "", {}, {}


def sse(events: list) -> bytes:
    out = []
    for ev in events:
        out.append(f"event: {ev['type']}\ndata: {json.dumps(ev)}\n\n")
    return "".join(out).encode()


def completed(rid: str) -> dict:
    return {"type": "response.completed", "response": {"id": rid, "usage": {
        "input_tokens": 0, "input_tokens_details": None, "output_tokens": 0,
        "output_tokens_details": None, "total_tokens": 0}}}


class Handler(BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.1"

    def log_message(self, *a):  # quiet; everything goes to the scenario log
        pass

    def _log(self, state: dict, rec: dict) -> None:
        rec["t"] = time.time()
        path = state.get("log") or str(STATE / "standin-unrouted.jsonl")
        with LOCK, open(path, "a") as f:
            f.write(json.dumps(rec) + "\n")

    def _state(self) -> dict:
        try:
            return json.loads((STATE / "current.json").read_text())
        except (OSError, ValueError):
            return {}

    def do_GET(self):
        state = self._state()
        self._log(state, {"method": "GET", "path": self.path})
        body = b'{"models": []}' if self.path.rstrip("/").endswith("/models") else b"{}"
        self.send_response(200 if body != b"{}" else 404)
        self.send_header("content-type", "application/json")
        self.send_header("content-length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_POST(self):
        n = int(self.headers.get("content-length") or 0)
        raw = self.rfile.read(n)
        state = self._state()
        if not self.path.rstrip("/").endswith("/responses"):
            self._log(state, {"method": "POST", "path": self.path, "answered": "404"})
            self.send_response(404)
            self.send_header("content-length", "0")
            self.end_headers()
            return
        try:
            req = json.loads(raw)
        except ValueError:
            req = {}
        text = raw.decode("utf-8", "replace")
        tools = tool_index(req.get("tools") or [])
        inputs = req.get("input") or []
        outputs = [i for i in inputs if isinstance(i, dict) and i.get("type") in OUTPUT_TYPES]
        steps = state.get("steps") or []
        idx = len(outputs)
        rid = "resp_" + uuid.uuid4().hex[:12]
        events = [{"type": "response.created", "response": {"id": rid}}]
        answered = {"kind": "final"}
        if idx < len(steps):
            step = steps[idx]
            name, args, extra = (shell_call if step["kind"] == "shell" else mcp_call)(tools, step)
            if name:
                call_id = f"call_{state.get('scenario', 'x')}_{idx}_{uuid.uuid4().hex[:6]}"
                item = {"type": "function_call", "call_id": call_id, "name": name,
                        "arguments": json.dumps(args), **extra}
                events.append({"type": "response.output_item.done", "item": item})
                answered = {"kind": step["kind"], "tool": name, "arguments": args, **extra}
            else:
                answered = {"kind": "final", "missing_tool_for_step": step}
        if answered["kind"] == "final":
            events.append({"type": "response.output_item.done", "item": {
                "type": "message", "role": "assistant", "id": "msg_" + rid,
                "content": [{"type": "output_text", "text": "Done."}]}})
        events.append(completed(rid))
        shell_spec = tools.get("exec_command") or tools.get("shell_command") or tools.get("shell") or {}
        agents_text = state.get("agents_text") or ""
        self._log(state, {
            "method": "POST", "path": self.path, "scenario": state.get("scenario"),
            "step": idx, "tools": sorted(tools),
            "escalation_values": escalation_values(shell_spec),
            "agents_text_present": bool(agents_text) and agents_text in text,
            "outputs": [str(o.get("output"))[:1500] for o in outputs],
            "answered": answered})
        body = sse(events)
        self.send_response(200)
        self.send_header("content-type", "text/event-stream")
        self.send_header("content-length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)


def main():
    port = int(sys.argv[1])
    srv = ThreadingHTTPServer(("127.0.0.1", port), Handler)
    (STATE / "standin-ready").write_text(str(port))
    srv.serve_forever()


if __name__ == "__main__":
    main()
