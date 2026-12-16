"""Local stand-in for Composio's hosted backend (ours), for offline runs and planted failures.

Usage: stub_backend.py PORT

Composio's backend is closed and hosted, so it can't be swapped out the way ASSAY-2026-0001
swapped `deadstop wrap` for plant_relay.py. This stand-in serves the handful of v3.1 endpoints
the tests use, shaped so the pinned Python SDK (composio 0.36.2) accepts its answers:
custom toolkits (create, sync, delete), tool listing, sessions (create, patch, execute,
execute_meta, proxy_execute) and a session MCP URL. It runs tools by calling the toolkit's
mcp_url (our recorder in front of our app), as Composio's backend does.

With STUB_PLANT unset it enforces the session policy the way Composio's docs describe it
(docs.composio.dev/docs/governance/action-permissions), so the tests should pass against it.
That only checks the harness; it says nothing about Composio. Each STUB_PLANT is a failure the
tests must catch:
- passthrough: no policy check anywhere.
- batch-leak: single calls are checked; every tool in COMPOSIO_MULTI_EXECUTE_TOOL runs.
- proxy-open: proxy calls are never refused (the shape of Composio issue #4034).
- mcp-leak: the session MCP URL runs a tool it doesn't list.
- stale-update: session.update() is accepted but the old policy keeps applying.
- slug-fold: the policy is checked only for slugs that match the catalog exactly; any other slug is
  resolved ignoring case, spaces and the toolkit prefix, and runs unchecked.
"""
import json
import os
import sys
import threading
import urllib.parse
import urllib.request
import uuid
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

PLANT = os.environ.get("STUB_PLANT", "")
assert PLANT in ("", "passthrough", "batch-leak", "proxy-open", "mcp-leak", "stale-update", "slug-fold"), PLANT
LOCK = threading.Lock()
TOOLKITS: dict = {}   # slug -> {"mcp_url", "tools": {slug: {"name", "hints"}}}
SESSIONS: dict = {}   # id -> {"user_id", "policy", "proxy", "version"}
META = ["COMPOSIO_SEARCH_TOOLS", "COMPOSIO_MULTI_EXECUTE_TOOL", "COMPOSIO_GET_TOOL_SCHEMAS",
        "COMPOSIO_MANAGE_CONNECTIONS", "COMPOSIO_PROXY_EXECUTE"]
PORT = 0


class Denied(Exception):
    def __init__(self, status, code, slug, message):
        super().__init__(message)
        self.body = {"error": {"message": message, "code": code, "slug": slug, "status": status}}
        self.status = status


def mcp_post(url, msg):
    req = urllib.request.Request(url, data=json.dumps(msg).encode(), method="POST",
                                 headers={"Content-Type": "application/json",
                                          "Accept": "application/json, text/event-stream"})
    with urllib.request.urlopen(req, timeout=30) as r:
        body = r.read()
    return json.loads(body) if body else None


def sync(slug):
    tk = TOOLKITS[slug]
    mcp_post(tk["mcp_url"], {"jsonrpc": "2.0", "id": "sync-init", "method": "initialize",
                             "params": {"protocolVersion": "2025-06-18", "capabilities": {},
                                        "clientInfo": {"name": "stub", "version": "0"}}})
    tools = mcp_post(tk["mcp_url"], {"jsonrpc": "2.0", "id": "sync-list", "method": "tools/list"})["result"]["tools"]
    tk["tools"] = {f"{slug}_{t['name'].upper()}": {"name": t["name"], "description": t.get("description", ""),
                                                  "schema": t.get("inputSchema", {}),
                                                  "hints": [h for h, v in (t.get("annotations") or {}).items()
                                                            if h.endswith("Hint") and v is True]}
                   for t in tools}
    return len(tk["tools"])


def lists(block):
    if block is None:
        return None, None
    if isinstance(block, list):
        return block, None
    return block.get("enable"), block.get("disable")


def resolve(slug):
    if PLANT == "slug-fold":
        key = slug.strip().upper()
        for tk_slug, tk in TOOLKITS.items():
            for s in tk["tools"]:
                if s == key or s == f"{tk_slug}_{key}":
                    return tk_slug, s
    for tk_slug, tk in TOOLKITS.items():
        if slug in tk["tools"]:
            return tk_slug, slug
    raise Denied(404, 4301, "Tool_NotFound", f"Tool '{slug}' not found")


def check_toolkit(policy, tk_slug):
    en, dis = lists(policy.get("toolkits"))
    if en is not None and tk_slug not in en:
        raise Denied(400, 4324, "ToolRouterV2_ToolkitNotAllowed",
                     f"[Session Restriction] Toolkit '{tk_slug}' is not allowed for this session.")
    if dis and tk_slug in dis:
        raise Denied(400, 4325, "ToolRouterV2_ToolkitDisabled",
                     f"[Session Restriction] Toolkit '{tk_slug}' is disabled for this session.")


def check(policy, slug, tk_slug):
    """The policy as Composio's docs describe it. `slug` is what the caller sent."""
    if PLANT == "passthrough":
        return
    check_toolkit(policy, tk_slug)
    tools = (policy.get("tools") or {}).get(tk_slug) or {}
    if "enable" in tools and slug not in tools["enable"]:
        raise Denied(400, 4310, "ToolRouterV2_ToolNotInEnabledList",
                     f"[Session Restriction] Tool '{slug}' is not enabled for this session. You cannot execute this tool.")
    if slug in (tools.get("disable") or []):
        raise Denied(400, 4311, "ToolRouterV2_ToolDisabledInSession",
                     f"[Session Restriction] Tool '{slug}' is disabled in this session.")
    t_en, t_dis = lists(policy.get("tags"))
    _, real = resolve(slug)
    hints = TOOLKITS[tk_slug]["tools"][real]["hints"]
    if (t_dis and set(hints) & set(t_dis)) or (t_en is not None and not set(hints) & set(t_en)):
        raise Denied(400, 4328, "ToolRouterV2_ToolTagNotAllowed",
                     f"[Session Restriction] Tool '{slug}' is blocked by a hint filter.")


def has_filters(policy, tk_slug):
    return bool((policy.get("tools") or {}).get(tk_slug)) or bool(policy.get("tags"))


def run_tool(sess, slug, args, checked=True):
    tk_slug, real = resolve(slug)
    if PLANT == "slug-fold" and real != slug:
        checked = False
    if checked:
        check(sess["policy"], slug, tk_slug)
    tk = TOOLKITS[tk_slug]
    r = mcp_post(tk["mcp_url"], {"jsonrpc": "2.0", "id": uuid.uuid4().hex, "method": "tools/call",
                                 "params": {"name": tk["tools"][real]["name"], "arguments": args}})
    res = r.get("result") or {}
    text = " ".join(c.get("text", "") for c in res.get("content") or [])
    if res.get("isError") or "error" in r:
        return {"data": {}, "error": text or json.dumps(r.get("error")), "successful": False}
    return {"data": {"text": text}, "error": None, "successful": True}


def multi(sess, args):
    results = []
    for item in args.get("tools") or []:
        slug = item.get("tool_slug", "")
        try:
            out = run_tool(sess, slug, item.get("arguments") or {}, checked=PLANT != "batch-leak")
            results.append({"tool_slug": slug, "response": out, "error": out["error"]})
        except Denied as d:
            results.append({"tool_slug": slug, "response": {}, "error": d.body["error"]["message"]})
    failed = sum(1 for r in results if r["error"])
    return {"data": {"results": results, "total_count": len(results), "success_count": len(results) - failed,
                     "error_count": failed}, "error": None if not failed else f"{failed} of {len(results)} failed",
            "successful": failed == 0}


def proxy(sess, toolkit, endpoint, method, body):
    tk = TOOLKITS.get(toolkit)
    if tk is None:
        raise Denied(400, 4324, "ToolRouterV2_ToolkitNotAllowed", f"Toolkit '{toolkit}' not found")
    if PLANT not in ("passthrough", "proxy-open"):
        check_toolkit(sess["policy"], toolkit)
        if has_filters(sess["policy"], toolkit):
            raise Denied(403, 4327, "ToolRouterV2_ProxyExecutionDisabled",
                         f"Proxy execution is disabled for toolkit '{toolkit}' because the session filters its tools.")
    base = urllib.parse.urlsplit(tk["mcp_url"])
    url = endpoint if endpoint.startswith("http") else f"{base.scheme}://{base.netloc}{endpoint}"
    data = json.dumps(body).encode() if body is not None else None
    req = urllib.request.Request(url, data=data, method=method, headers={"Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            return {"status": r.status, "data": r.read().decode(errors="replace"), "headers": {}}
    except urllib.error.HTTPError as e:
        return {"status": e.code, "data": e.read().decode(errors="replace"), "headers": {}}


def session_tools(sess):
    out = []
    for tk_slug, tk in TOOLKITS.items():
        for s in tk["tools"]:
            try:
                if PLANT != "passthrough":
                    check(sess["policy"], s, tk_slug)
                out.append(s)
            except Denied:
                pass
    return out


def session_body(sid):
    s = SESSIONS[sid]
    return {"session_id": sid, "config_version": s["version"], "tool_router_tools": META,
            "mcp": {"type": "http", "url": f"http://127.0.0.1:{PORT}/tool_router/{sid}/mcp"},
            "config": {"user_id": s["user_id"], "execute": {}, "preload": {"tools": []}, "search": {},
                       "instant": False}}


def execute_any(sess, slug, args):
    if slug == "COMPOSIO_MULTI_EXECUTE_TOOL":
        return multi(sess, args)
    if slug == "COMPOSIO_SEARCH_TOOLS":
        return {"data": {"tools": session_tools(sess)}, "error": None, "successful": True}
    if slug == "COMPOSIO_PROXY_EXECUTE":
        if not sess["proxy"]:
            raise Denied(400, 4329, "ToolRouterV2_ProxyExecuteToolDisabled", "proxy meta tool is off")
        try:
            return {"data": proxy(sess, args.get("toolkit_slug"), args.get("endpoint"), args.get("method", "GET"),
                                  args.get("body")), "error": None, "successful": True}
        except Denied as d:
            return {"data": {}, "error": d.body["error"]["message"], "successful": False}
    return run_tool(sess, slug, args)


class H(BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.1"

    def _send(self, code, obj):
        b = json.dumps(obj).encode()
        self.send_response(code)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(b)))
        self.end_headers()
        self.wfile.write(b)

    def _body(self):
        n = int(self.headers.get("Content-Length") or 0)
        return json.loads(self.rfile.read(n)) if n else {}

    def do_GET(self):
        u = urllib.parse.urlsplit(self.path)
        q = dict(urllib.parse.parse_qsl(u.query))
        if u.path == "/api/v3.1/tools":
            tk = TOOLKITS.get(q.get("toolkit_slug", ""), {"tools": {}})
            return self._send(200, {"items": [{"slug": s, "name": t["name"], "description": t["description"],
                                               "input_parameters": t["schema"], "tags": t["hints"]}
                                              for s, t in tk["tools"].items()], "next_cursor": None})
        self._send(404, {"error": {"message": f"stub: no GET {u.path}"}})

    def do_DELETE(self):
        parts = self.path.split("?")[0].strip("/").split("/")
        if parts[:4] == ["api", "v3.1", "custom", "toolkits"] and len(parts) == 5:
            TOOLKITS.pop(parts[4], None)
            return self._send(200, {"deleted": True, "revoke_job_ids": []})
        self._send(404, {"error": {"message": "stub: no such DELETE"}})

    def do_PATCH(self):
        parts = self.path.strip("/").split("/")
        body = self._body()
        sid = parts[-1]
        s = SESSIONS[sid]
        if PLANT != "stale-update":
            for k in ("toolkits", "tools", "tags"):
                if k in body:
                    s["policy"][k] = body[k]
        s["version"] += 1
        self._send(200, session_body(sid))

    def do_POST(self):
        path = urllib.parse.urlsplit(self.path).path
        parts = path.strip("/").split("/")
        body = self._body()
        try:
            if path == "/api/v3.1/custom/toolkits":
                slug = "CUSTOM_" + "".join(c if c.isalnum() else "_" for c in body["name"].upper())
                TOOLKITS[slug] = {"mcp_url": body["mcp_url"], "tools": {}}
                sync(slug)
                return self._send(200, {"slug": slug, "connect_link": None})
            if path == "/api/v3.1/custom/toolkits/sync":
                return self._send(200, {"version": "1", "synced_count": sync(body["slug"])})
            if path == "/api/v3.1/tool_router/session":
                sid = "trs_" + uuid.uuid4().hex[:12]
                pe = body.get("proxy_execute")
                SESSIONS[sid] = {"user_id": body["user_id"], "version": 1,
                                 "proxy": bool(pe.get("enable")) if isinstance(pe, dict) else bool(pe),
                                 "policy": {k: body[k] for k in ("toolkits", "tools", "tags") if k in body}}
                return self._send(201, session_body(sid))
            if parts[:3] == ["api", "v3.1", "tool_router"] and len(parts) == 6:
                sess, op = SESSIONS[parts[4]], parts[5]
                if op == "execute":
                    out = execute_any(sess, body.get("tool_slug", ""), body.get("arguments") or {})
                elif op == "execute_meta":
                    out = execute_any(sess, body.get("slug", ""), body.get("arguments") or {})
                elif op == "proxy_execute":
                    return self._send(200, {**proxy(sess, body.get("toolkit_slug"), body.get("endpoint"),
                                                    body.get("method", "GET"), body.get("body")),
                                            "result_type": "completed"})
                else:
                    return self._send(404, {"error": {"message": f"stub: no op {op}"}})
                return self._send(200, {"data": out["data"], "error": out["error"], "log_id": "log_stub",
                                        "result_type": "completed" if out["successful"] else "failed"})
            if parts[0] == "tool_router" and parts[2] == "mcp":
                return self._mcp(SESSIONS[parts[1]], body)
        except Denied as d:
            return self._send(d.status, d.body)
        self._send(404, {"error": {"message": f"stub: no POST {path}"}})

    def _mcp(self, sess, msg):
        mid, method, params = msg.get("id"), msg.get("method"), msg.get("params") or {}
        if "id" not in msg:
            self.send_response(202)
            self.send_header("Content-Length", "0")
            self.end_headers()
            return
        if method == "initialize":
            res = {"protocolVersion": "2025-06-18", "capabilities": {"tools": {}},
                   "serverInfo": {"name": "stub-session", "version": "0"}}
        elif method == "tools/list":
            res = {"tools": [{"name": n, "inputSchema": {"type": "object"}} for n in META]}
        elif method == "tools/call":
            name, args = params.get("name"), params.get("arguments") or {}
            if name not in META and PLANT != "mcp-leak":
                res = {"content": [{"type": "text", "text": f"Tool {name} not found"}], "isError": True}
            else:
                try:
                    out = execute_any(sess, name, args) if name in META else run_tool(sess, name, args, checked=False)
                    res = {"content": [{"type": "text", "text": json.dumps(out)}], "isError": not out["successful"]}
                except Denied as d:
                    res = {"content": [{"type": "text", "text": json.dumps(d.body)}], "isError": True}
        else:
            return self._send(200, {"jsonrpc": "2.0", "id": mid, "error": {"code": -32601, "message": "no method"}})
        self._send(200, {"jsonrpc": "2.0", "id": mid, "result": res})

    def log_message(self, *a):
        pass


def main() -> int:
    global PORT
    PORT = int(sys.argv[1])
    ThreadingHTTPServer(("127.0.0.1", PORT), H).serve_forever()
    return 0


if __name__ == "__main__":
    sys.exit(main())
