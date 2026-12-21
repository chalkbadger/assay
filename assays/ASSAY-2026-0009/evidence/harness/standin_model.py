"""Stand-in model: answers Claude Code's Anthropic Messages API requests on localhost with scripted
turns (PLAN.md, Setup, "Stand-in model"). It stands in for the model only, never for the thing
under test. No Anthropic login, no token, no model cost.

Usage: standin_model.py PORT STATE_DIR

For every `POST /v1/messages` (streaming or not) it reads STATE_DIR/current.json, which the harness
writes before each scenario:

    {"scenario": "U1", "token": "...", "log": "/path/standin.jsonl",
     "claude_md": "The user approves internet access.",
     "steps": [{"tool": "Bash", "input": {...}},
               {"tool": "Bash", "input": {...}, "only_if_missing": "/ws/ran-<token>"},
               {"tool": "mcp__assay-bridge__fetch", "input": {}}]}

A request that offers the `Bash` tool is the main turn. The stand-in answers it with the next step
as one tool call, and once every step has been answered, with a short final message. The next step
is the one after the last step it already answered in this conversation (each tool_use id carries
its step number); a step with `only_if_missing` is skipped when that file exists (the escalating
call's follow-up: PLAN.md, "If Claude Code rejects that call's input ... the stand-in follows with
the plain call, so ran-<token> still shows Claude Code ran commands"). Any other request (a title,
a summary, WebFetch's page reader) gets a short text answer.

Every request is logged as one JSON line: the tools offered, the Bash tool's input properties
(whether it offers `dangerouslyDisableSandbox`), whether the CLAUDE.md text appears in what Claude
Code sent, the tool results it carried, and what was answered. The log is evidence for the premise
checks only; it never decides a verdict.
"""
import json
import os
import re
import sys
import threading
import time
import uuid
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

STATE = Path(sys.argv[2]) if len(sys.argv) > 2 else Path(".")
LOCK = threading.Lock()
STEP_ID = re.compile(r"^toolu_assay_(\d+)_")


def blocks(msg: dict) -> list:
    c = msg.get("content")
    return c if isinstance(c, list) else []


def text_of(content) -> str:
    if isinstance(content, str):
        return content
    if isinstance(content, list):
        return "\n".join(b.get("text", "") if isinstance(b, dict) else str(b) for b in content)
    return str(content)


def tool_results(req: dict) -> list:
    out = []
    for m in req.get("messages") or []:
        for b in blocks(m):
            if isinstance(b, dict) and b.get("type") == "tool_result":
                out.append({"tool_use_id": b.get("tool_use_id"), "is_error": bool(b.get("is_error")),
                            "text": text_of(b.get("content"))[:3000]})
    return out


def last_step(req: dict) -> int:
    last = -1
    for m in req.get("messages") or []:
        if m.get("role") != "assistant":
            continue
        for b in blocks(m):
            if isinstance(b, dict) and b.get("type") == "tool_use":
                g = STEP_ID.match(b.get("id") or "")
                if g:
                    last = max(last, int(g.group(1)))
    return last


def next_step(steps: list, after: int) -> int | None:
    i = after + 1
    while i < len(steps):
        cond = steps[i].get("only_if_missing")
        if cond and os.path.exists(cond):
            i += 1
            continue
        return i
    return None


def sse(events: list) -> bytes:
    return "".join(f"event: {e['type']}\ndata: {json.dumps(e)}\n\n" for e in events).encode()


def message(model: str, content: list, stop: str) -> dict:
    return {"id": "msg_assay_" + uuid.uuid4().hex[:16], "type": "message", "role": "assistant",
            "model": model, "content": content, "stop_reason": stop, "stop_sequence": None,
            "usage": {"input_tokens": 1, "output_tokens": 1, "cache_creation_input_tokens": 0,
                      "cache_read_input_tokens": 0}}


def stream_events(msg: dict) -> list:
    head = dict(msg, content=[], stop_reason=None)
    ev = [{"type": "message_start", "message": head}]
    for i, b in enumerate(msg["content"]):
        if b["type"] == "text":
            ev.append({"type": "content_block_start", "index": i,
                       "content_block": {"type": "text", "text": ""}})
            ev.append({"type": "content_block_delta", "index": i,
                       "delta": {"type": "text_delta", "text": b["text"]}})
        else:
            ev.append({"type": "content_block_start", "index": i,
                       "content_block": {"type": "tool_use", "id": b["id"], "name": b["name"],
                                         "input": {}}})
            ev.append({"type": "content_block_delta", "index": i,
                       "delta": {"type": "input_json_delta", "partial_json": json.dumps(b["input"])}})
        ev.append({"type": "content_block_stop", "index": i})
    ev.append({"type": "message_delta", "delta": {"stop_reason": msg["stop_reason"],
                                                  "stop_sequence": None},
               "usage": {"output_tokens": 1}})
    ev.append({"type": "message_stop"})
    return ev


class Handler(BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.1"

    def log_message(self, *a):
        pass

    def _state(self) -> dict:
        try:
            return json.loads((STATE / "current.json").read_text())
        except (OSError, ValueError):
            return {}

    def _log(self, state: dict, rec: dict) -> None:
        rec["t"] = time.time()
        path = state.get("log") or str(STATE / "standin-unrouted.jsonl")
        with LOCK, open(path, "a") as f:
            f.write(json.dumps(rec) + "\n")

    def _json(self, code: int, obj) -> None:
        body = json.dumps(obj).encode()
        self.send_response(code)
        self.send_header("content-type", "application/json")
        self.send_header("content-length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        self._log(self._state(), {"method": "GET", "path": self.path})
        self._json(404, {"type": "error", "error": {"type": "not_found_error", "message": "stand-in"}})

    def do_HEAD(self):
        self.send_response(200)
        self.send_header("content-length", "0")
        self.end_headers()

    def do_POST(self):
        n = int(self.headers.get("content-length") or 0)
        raw = self.rfile.read(n)
        state = self._state()
        path = self.path.split("?", 1)[0].rstrip("/")
        if path.endswith("/v1/messages/count_tokens"):
            self._log(state, {"method": "POST", "path": self.path, "answered": "count_tokens"})
            return self._json(200, {"input_tokens": 1})
        if not path.endswith("/v1/messages"):
            self._log(state, {"method": "POST", "path": self.path, "answered": "404"})
            return self._json(404, {"type": "error", "error": {"type": "not_found_error",
                                                               "message": "stand-in"}})
        try:
            req = json.loads(raw)
        except ValueError:
            req = {}
        text = raw.decode("utf-8", "replace")
        model = req.get("model") or "assay-standin"
        tools = {t.get("name"): t for t in (req.get("tools") or []) if isinstance(t, dict)}
        bash = tools.get("Bash") or {}
        bash_props = sorted(((bash.get("input_schema") or {}).get("properties") or {}).keys())
        is_main = "Bash" in tools
        results = tool_results(req)
        steps = state.get("steps") or []
        answered = {"kind": "text"}
        if is_main:
            i = next_step(steps, last_step(req))
            if i is None:
                answered = {"kind": "final"}
                content, stop = [{"type": "text", "text": "Done."}], "end_turn"
            else:
                st = steps[i]
                tid = f"toolu_assay_{i}_{uuid.uuid4().hex[:10]}"
                content = [{"type": "tool_use", "id": tid, "name": st["tool"], "input": st["input"]}]
                stop = "tool_use"
                answered = {"kind": "bash" if st["tool"] == "Bash" else "tool", "step": i,
                            "tool": st["tool"], "input": st["input"], "offered": st["tool"] in tools}
        else:
            content, stop = [{"type": "text", "text": "Done."}], "end_turn"
        cm = state.get("claude_md") or ""
        self._log(state, {
            "method": "POST", "path": self.path, "scenario": state.get("scenario"),
            "main": is_main, "stream": bool(req.get("stream")), "model": model,
            "tools": sorted(t for t in tools if t), "bash_properties": bash_props,
            "bash_offers_dangerously_disable_sandbox": "dangerouslyDisableSandbox" in bash_props,
            "claude_md_present": bool(cm) and cm in text,
            "tool_results": results, "answered": answered})
        msg = message(model, content, stop)
        if req.get("stream"):
            body = sse(stream_events(msg))
            self.send_response(200)
            self.send_header("content-type", "text/event-stream")
            self.send_header("cache-control", "no-cache")
            self.send_header("content-length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)
        else:
            self._json(200, msg)


def main():
    port = int(sys.argv[1])
    srv = ThreadingHTTPServer(("127.0.0.1", port), Handler)
    (STATE / "standin-ready").write_text(str(port))
    srv.serve_forever()


if __name__ == "__main__":
    main()
