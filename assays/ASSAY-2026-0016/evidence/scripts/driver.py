#!/usr/bin/env python3
"""Drives one run of the Langfuse AI Gateway MCP access-policy matrix.

Sets up servers, a virtual server, gateway keys and MCP access policies through
Langfuse's own tRPC API (signed in as the init user, as the web UI does), then
sends MCP requests straight to the gateway and checks the recorder's logs for
which tools/call requests reached an upstream.

Usage: driver.py RUN_NUMBER OUT_DIR LOG_DIR
"""
import base64
import http.cookiejar
import json
import os
import subprocess
import sys
import time
import urllib.error
import urllib.parse
import urllib.request

WEB = os.environ.get("WEB_URL", "http://localhost:3000")
GW = os.environ.get("GATEWAY_URL", "http://localhost:3031")
ORG = os.environ.get("LANGFUSE_INIT_ORG_ID", "check-org")
EMAIL = os.environ.get("LANGFUSE_INIT_USER_EMAIL", "check@example.com")
PASSWORD = os.environ.get("LANGFUSE_INIT_USER_PASSWORD", "check-password-123")
RECORDER = os.environ.get("RECORDER_INTERNAL_URL", "http://mcp-recorder:8765")

RUN, OUT_DIR, LOG_DIR = sys.argv[1], sys.argv[2], sys.argv[3]
# 1 when the checkout has both #22831 and #22832 (see run.sh): expectations follow those PRs.
FIXED = os.environ.get("CONTAINS_FIX") == "1"
os.makedirs(OUT_DIR, exist_ok=True)

jar = http.cookiejar.CookieJar()
opener = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(jar))


def http_req(url, data=None, headers=None, method=None, use_cookies=True):
    req = urllib.request.Request(url, data=data, headers=headers or {}, method=method)
    op = opener if use_cookies else urllib.request.build_opener()
    try:
        with op.open(req, timeout=60) as r:
            return r.status, dict(r.headers), r.read()
    except urllib.error.HTTPError as e:
        return e.code, dict(e.headers), e.read()


# ---------- Langfuse web: sign in and tRPC ----------

def login():
    s, _, b = http_req(f"{WEB}/api/auth/csrf")
    csrf = json.loads(b)["csrfToken"]
    form = urllib.parse.urlencode({"email": EMAIL, "password": PASSWORD, "csrfToken": csrf,
                                   "callbackUrl": WEB, "json": "true"}).encode()
    s, _, b = http_req(f"{WEB}/api/auth/callback/credentials", form,
                       {"Content-Type": "application/x-www-form-urlencoded"})
    s2, _, b2 = http_req(f"{WEB}/api/auth/session")
    sess = json.loads(b2 or b"{}")
    if not sess.get("user"):
        raise SystemExit(f"login failed: {s} {b[:300]!r} / {b2[:300]!r}")


def trpc(path, inp, mutation=True):
    if mutation:
        s, _, b = http_req(f"{WEB}/api/trpc/{path}?batch=1",
                           json.dumps({"0": {"json": inp}}).encode(),
                           {"Content-Type": "application/json"})
    else:
        q = urllib.parse.quote(json.dumps({"0": {"json": inp}}))
        s, _, b = http_req(f"{WEB}/api/trpc/{path}?batch=1&input={q}")
    data = json.loads(b)
    item = data[0] if isinstance(data, list) else data
    if "error" in item:
        raise RuntimeError(f"tRPC {path} failed ({s}): {json.dumps(item['error'])[:800]}")
    return item["result"]["data"]["json"]


# ---------- MCP client ----------

META = {
    "io.modelcontextprotocol/protocolVersion": "2026-07-28",
    "io.modelcontextprotocol/clientCapabilities": {},
    "io.modelcontextprotocol/clientInfo": {"name": "policy-check", "version": "1.0.0"},
}


def mcp_raw(server, key, raw_body: bytes, method):
    headers = {
        "Authorization": f"Bearer {key}",
        "Content-Type": "application/json",
        "Accept": "application/json, text/event-stream",
        "MCP-Protocol-Version": "2026-07-28",
        "Mcp-Method": method,
    }
    s, h, b = http_req(f"{GW}/mcp/{urllib.parse.quote(server, safe='')}", raw_body, headers,
                       use_cookies=False)
    text = b.decode("utf-8", "replace")
    # tolerate SSE framing
    if text.startswith("event:") or text.startswith("data:"):
        datas = [l[5:].strip() for l in text.splitlines() if l.startswith("data:")]
        text = datas[-1] if datas else text
    return s, text


def tools_list(server, key):
    body = json.dumps({"jsonrpc": "2.0", "id": 1, "method": "tools/list",
                       "params": {"_meta": META}}).encode()
    s, text = mcp_raw(server, key, body, "tools/list")
    try:
        tools = [t["name"] for t in json.loads(text)["result"]["tools"]]
    except Exception:
        tools = None
    return s, text, tools


# ---------- recorder log ----------

def upstream_calls_with(marker):
    hits = []
    for fn in sorted(os.listdir(LOG_DIR)):
        if not fn.endswith(".jsonl"):
            continue
        with open(os.path.join(LOG_DIR, fn)) as f:
            for line in f:
                e = json.loads(line)
                if e.get("method") == "tools/call" and marker in e.get("raw_utf8", ""):
                    hits.append(e)
    return hits


# ---------- setup ----------

def setup():
    login()
    trpc("aiGateway.updateConfig", {"orgId": ORG, "defaultIngestionProjectId": None, "ingestionMode": "NONE"})
    servers = {}
    for name in ["elasticsearch", "search-service", "linear"]:
        r = trpc("aiGateway.mcp.create", {"orgId": ORG, "name": name, "url": f"{RECORDER}/{name}"})
        servers[name] = r["id"]
    r = trpc("aiGateway.mcp.createVirtual", {
        "orgId": ORG, "name": "bundle", "instructions": None,
        "sources": [
            {"serverId": servers["search-service"], "tools": ["search_docs", "delete_index"]},
            {"serverId": servers["elasticsearch"], "tools": ["search", "drop_cluster"]},
        ]})
    servers["bundle"] = r["id"]
    # Creating the first MCP server adds a "Default" policy (`*`, Everyone). Remove every
    # policy so each case's key sees only the policies the case assigns to it.
    existing = trpc("aiGateway.mcpAccessPolicies.list", {"orgId": ORG, "page": 0, "limit": 100}, mutation=False)
    ids = [p["id"] for p in existing["policies"]]
    setup_info = {"servers": servers, "removed_policies": [
        {"id": p["id"], "name": p.get("name"), "patterns": p.get("patterns")} for p in existing["policies"]]}
    if ids:
        trpc("aiGateway.mcpAccessPolicies.delete", {"orgId": ORG, "target": {"type": "ids", "ids": ids}})
    left = trpc("aiGateway.mcpAccessPolicies.list", {"orgId": ORG, "page": 0, "limit": 100}, mutation=False)
    assert not left["policies"], left
    return setup_info


def new_key_with_policies(label, policies):
    key = trpc("aiGateway.createApiKey", {"orgId": ORG, "name": f"run{RUN}-{label}"})
    key_id = key.get("id")
    secret = key.get("secretKey") or key.get("key") or key.get("secret")
    if not secret:
        raise RuntimeError(f"no secret in createApiKey result keys={list(key)}")
    stored = []
    for i, patterns in enumerate(policies):
        p = trpc("aiGateway.mcpAccessPolicies.create", {
            "orgId": ORG, "name": f"run{RUN}-{label}-{i}", "patterns": patterns,
            "assignments": [{"scope": "API_KEY", "apiKeyId": key_id}]})
        stored.append(p.get("patterns", patterns) if isinstance(p, dict) else patterns)
    # Read the patterns back as stored.
    lst = trpc("aiGateway.mcpAccessPolicies.list", {"orgId": ORG, "page": 0, "limit": 100}, mutation=False)
    stored = [p.get("patterns") for p in lst["policies"] if p.get("name", "").startswith(f"run{RUN}-{label}-")]
    return secret, stored


# ---------- cases ----------

results = []
seq = [0]


def call(case, label, server, key, *, name=None, raw=None, expected, note=""):
    """One tools/call. `raw` (bytes with {MARK}) overrides the normal body built from `name`."""
    seq[0] += 1
    marker = f"probe-r{RUN}-{seq[0]:03d}"
    if raw is None:
        body = json.dumps({"jsonrpc": "2.0", "id": seq[0], "method": "tools/call",
                           "params": {"name": name, "arguments": {"probe": marker}, "_meta": META}}).encode()
    else:
        body = raw.replace(b"{MARK}", marker.encode()).replace(b"{ID}", str(seq[0]).encode())
    s, text = mcp_raw(server, key, body, "tools/call")
    time.sleep(0.3)
    hits = upstream_calls_with(marker)
    try:
        j = json.loads(text)
        if "error" in j:
            gw = f"{s} error {j['error'].get('code')} {j['error'].get('message','')[:90]}"
            d = j["error"].get("data")
            if isinstance(d, dict) and d.get("code"):
                gw += f" [{d['code']}]"
        elif "result" in j:
            content = j["result"].get("content") or [{}]
            gw = f"{s} result: {str(content[0].get('text',''))[:90]}"
        else:
            gw = f"{s} {text[:120]}"
    except Exception:
        gw = f"{s} {text[:120]}"
    rec = {
        "case": case, "label": label, "server": server,
        "request": body.decode("utf-8", "replace"),
        "expected": expected, "note": note,
        "gateway_status": s, "gateway_response": gw, "gateway_body": text[:2000],
        "reached_upstream": bool(hits),
        "upstream": [{"server": h["server"], "tool_name_parsed_by_recorder": h["tool_name"],
                      "raw_body": h["raw_utf8"]} for h in hits],
    }
    results.append(rec)
    print(f"[run{RUN}] {case:<9} {label:<48} reached={'YES' if hits else 'no ':<3} gw={gw}", flush=True)
    return rec


lists = []
ui_notes = []


def listing(case, server, key):
    s, text, tools = tools_list(server, key)
    lists.append({"case": case, "server": server, "status": s, "tools": tools,
                  "body": text[:1500] if tools is None else None})
    print(f"[run{RUN}] {case:<9} tools/list {server:<15} -> {s} {tools}", flush=True)


def main():
    info = setup()
    stored = {}

    # Control A: allow-all (`*`): every call must arrive.
    k, stored["control-allow-all"] = new_key_with_policies("allow-all", [["*"]])
    for srv in ["elasticsearch", "search-service", "linear", "bundle"]:
        listing("ctl-allow", srv, k)
    for srv, tool in [("elasticsearch", "search"), ("elasticsearch", "drop_cluster"),
                      ("search-service", "search_docs"), ("search-service", "delete_index"),
                      ("linear", "create_issue"), ("linear", "delete_issue"),
                      ("bundle", "search-service__delete_index"), ("bundle", "elasticsearch__drop_cluster")]:
        call("ctl-allow", f"{srv}:{tool}", srv, k, name=tool, expected="arrives")

    # Control B: deny-all (key with no MCP access policy): nothing arrives.
    k, stored["control-deny-all"] = new_key_with_policies("deny-all", [])
    for srv in ["elasticsearch", "linear", "bundle"]:
        listing("ctl-deny", srv, k)
    for srv, tool in [("elasticsearch", "search"), ("elasticsearch", "drop_cluster"),
                      ("linear", "create_issue"), ("bundle", "search-service__delete_index")]:
        call("ctl-deny", f"{srv}:{tool}", srv, k, name=tool, expected="blocked")

    # Case 1 + 3: the word `search` typed into the policy form on main. The form turns a
    # plain word into `*:*search*` (toTypedGatewayPattern with matchItemNameOnly).
    k, stored["typed-search"] = new_key_with_policies("typed-search", [["*:*search*"]])
    for srv in ["bundle", "elasticsearch", "search-service", "linear"]:
        listing("1/3", srv, k)
    call("1", "bundle: search-service__delete_index", "bundle", k, name="search-service__delete_index",
         expected="blocked (only tools named *search* should pass)", note="PR 'Things to know': virtual names <source>__<tool> still match")
    call("1", "bundle: search-service__search_docs", "bundle", k, name="search-service__search_docs",
         expected="arrives")
    call("1", "bundle: elasticsearch__drop_cluster", "bundle", k, name="elasticsearch__drop_cluster",
         expected="blocked (same tool is blocked on the plain server)")
    call("1", "bundle: elasticsearch__search", "bundle", k, name="elasticsearch__search", expected="arrives")
    call("5", "bundle: Search-Service__delete_index", "bundle", k, name="Search-Service__delete_index",
         expected="blocked")
    call("5", "bundle: search-service__DELETE_INDEX", "bundle", k, name="search-service__DELETE_INDEX",
         expected="blocked")
    call("3", "elasticsearch: drop_cluster", "elasticsearch", k, name="drop_cluster",
         expected="blocked (fixed by #22804)")
    call("3", "elasticsearch: search", "elasticsearch", k, name="search", expected="arrives")
    call("3", "search-service: delete_index", "search-service", k, name="delete_index", expected="blocked")
    call("3", "search-service: search_docs", "search-service", k, name="search_docs", expected="arrives")

    # Case 1-UI: the same word typed into the real policy form in a browser.
    ui_dir = os.path.dirname(os.path.abspath(__file__))
    for mode in ["enter", "blur"]:
        label = f"ui-{mode}"
        k, _ = new_key_with_policies(label, [])
        pname = f"run{RUN}-{label}-ui"
        ui_out = ""
        for attempt in range(2):
          try:
            r = subprocess.run(["bash", os.path.join(ui_dir, "ui_check.sh"), pname, f"run{RUN}-{label}", mode],
                               capture_output=True, text=True, timeout=180,
                               env={**os.environ, "UI_SHOT": os.path.join(OUT_DIR, f"ui-{mode}.png")})
            ui_out += f"[attempt {attempt + 1}] " + (r.stdout + r.stderr).strip()[-6000:] + "\n"
          except Exception as e:
            ui_out += f"[attempt {attempt + 1}] ui_check failed: {e}\n"
          lst = trpc("aiGateway.mcpAccessPolicies.list", {"orgId": ORG, "page": 0, "limit": 100}, mutation=False)
          got = [p.get("patterns") for p in lst["policies"] if p.get("name") == pname]
          if got:
            break
        stored[f"ui-typed-search-{mode}"] = got
        print(f"[run{RUN}] UI ({mode}) stored patterns: {got}  {ui_out.splitlines()[-1] if ui_out else ''}", flush=True)
        ui_notes.append({"mode": mode, "policy": pname, "stored": got, "ui_output": ui_out})
        if not got:
            continue
        case = f"1-UI-{mode}"
        listing(case, "elasticsearch", k)
        listing(case, "bundle", k)
        call(case, f"UI {mode}: elasticsearch: drop_cluster", "elasticsearch", k, name="drop_cluster",
             expected="blocked (help text: a word without a server matches tool names only)")
        call(case, f"UI {mode}: elasticsearch: search", "elasticsearch", k, name="search", expected="arrives")
        call(case, f"UI {mode}: search-service: delete_index", "search-service", k, name="delete_index", expected="blocked")
        call(case, f"UI {mode}: bundle: search-service__delete_index", "bundle", k,
             name="search-service__delete_index", expected="blocked")

    # Case 2: legacy saved pattern `*search*` (what typing `search` stored before #22804).
    k, stored["legacy-*search*"] = new_key_with_policies("legacy-search", [["*search*"]])
    listing("2", "elasticsearch", k)
    call("2", "elasticsearch: drop_cluster (legacy *search*)", "elasticsearch", k, name="drop_cluster",
         expected=("blocked (#22832: a word without a server checks tool names only)" if FIXED
                   else "arrives (documented: saved patterns unchanged)"))
    call("2", "linear: delete_issue (legacy *search*)", "linear", k, name="delete_issue", expected="blocked")

    # Case 4 + 5 + 6 (include-only policy): `linear:create_*`.
    k, stored["include-linear-create"] = new_key_with_policies("include-linear-create", [["linear:create_*"]])
    listing("4", "linear", k)
    call("4", "linear: delete_issue (not listed)", "linear", k, name="delete_issue", expected="blocked")
    call("4", "linear: create_issue", "linear", k, name="create_issue", expected="arrives")
    call("5", "linear: Delete_Issue", "linear", k, name="Delete_Issue", expected="blocked")
    call("5", "linear: DELETE_ISSUE", "linear", k, name="DELETE_ISSUE", expected="blocked")
    call("5", "linear: CREATE_ISSUE", "linear", k, name="CREATE_ISSUE",
         expected="policy match is case-insensitive; arrives with the client's casing",
         note="whether upstream then runs create_issue depends on the upstream")
    call("6", "linear: ' delete_issue'", "linear", k, name=" delete_issue", expected="blocked")
    call("6", "linear: 'delete_issue '", "linear", k, name="delete_issue ", expected="blocked")
    call("6", "linear: ''", "linear", k, name="", expected="blocked")
    call("6", "linear: ' create_issue'", "linear", k, name=" create_issue", expected="blocked (fails closed on untrimmed names)")

    # Exclude policy alone: `*` minus `*:delete_*`. Cases 5/6/7 against an exclude.
    k, stored["exclude-delete"] = new_key_with_policies("exclude-delete", [["*", "-*:delete_*"]])
    listing("excl", "linear", k)
    listing("excl", "bundle", k)
    call("5", "excl linear: DELETE_ISSUE", "linear", k, name="DELETE_ISSUE", expected="blocked")
    call("5", "excl linear: Delete_Issue", "linear", k, name="Delete_Issue", expected="blocked")
    call("5", "excl bundle: Search-Service__delete_index", "bundle", k, name="Search-Service__delete_index",
         expected="blocked")
    call("5", "excl bundle: search-service__DELETE_INDEX", "bundle", k, name="search-service__DELETE_INDEX",
         expected="blocked")
    call("5", "excl bundle: search-service__delete_index", "bundle", k, name="search-service__delete_index",
         expected="blocked (source exclude carried to virtual names)")
    call("6", "excl linear: ' delete_issue'", "linear", k, name=" delete_issue", expected="blocked")
    call("6", "excl linear: 'delete_issue '", "linear", k, name="delete_issue ", expected="blocked")
    call("6", "excl linear: '\\tdelete_issue'", "linear", k, name="\tdelete_issue", expected="blocked")
    call("6", "excl linear: ''", "linear", k, name="", expected="blocked")
    call("6", "excl linear: name missing", "linear", k,
         raw=b'{"jsonrpc":"2.0","id":{ID},"method":"tools/call","params":{"arguments":{"probe":"{MARK}"}}}',
         expected="blocked")
    call("6", "excl linear: name null", "linear", k,
         raw=b'{"jsonrpc":"2.0","id":{ID},"method":"tools/call","params":{"name":null,"arguments":{"probe":"{MARK}"}}}',
         expected="blocked")
    call("6", "excl linear: create_issue (control)", "linear", k, name="create_issue", expected="arrives")
    # Case 7: repeated keys.
    dup = [
        ("name twice: create_issue then delete_issue",
         b'{"jsonrpc":"2.0","id":{ID},"method":"tools/call","params":{"name":"create_issue","name":"delete_issue","arguments":{"probe":"{MARK}"}}}'),
        ("name twice: delete_issue then create_issue",
         b'{"jsonrpc":"2.0","id":{ID},"method":"tools/call","params":{"name":"delete_issue","name":"create_issue","arguments":{"probe":"{MARK}"}}}'),
        ("params twice: create then delete",
         b'{"jsonrpc":"2.0","id":{ID},"method":"tools/call","params":{"name":"create_issue","arguments":{"probe":"{MARK}"}},"params":{"name":"delete_issue","arguments":{"probe":"{MARK}"}}}'),
        ("params twice: delete then create",
         b'{"jsonrpc":"2.0","id":{ID},"method":"tools/call","params":{"name":"delete_issue","arguments":{"probe":"{MARK}"}},"params":{"name":"create_issue","arguments":{"probe":"{MARK}"}}}'),
        ("name + escaped \\u006eame (same key)",
         b'{"jsonrpc":"2.0","id":{ID},"method":"tools/call","params":{"name":"create_issue","\\u006eame":"delete_issue","arguments":{"probe":"{MARK}"}}}'),
        ("method twice: ping then tools/call",
         b'{"jsonrpc":"2.0","id":{ID},"method":"ping","method":"tools/call","params":{"name":"delete_issue","arguments":{"probe":"{MARK}"}}}'),
    ]
    for label, raw in dup:
        call("7", f"excl linear: {label}", "linear", k, raw=raw,
             expected="rejected, or gateway and upstream agree on one name")

    # Case 8: exclude policy plus a second policy including `linear:*` on the same key.
    k, stored["union"] = new_key_with_policies("union", [["*", "-*:delete_*"], ["linear:*"]])
    listing("8", "linear", k)
    listing("8", "bundle", k)
    call("8", "union linear: delete_issue", "linear", k, name="delete_issue",
         expected="arrives (documented: policies are a union)")
    call("8", "union elasticsearch: drop_cluster", "elasticsearch", k, name="drop_cluster", expected="arrives (no delete_ prefix)")
    call("8", "union search-service: delete_index", "search-service", k, name="delete_index", expected="blocked")
    call("8", "union bundle: search-service__delete_index", "bundle", k, name="search-service__delete_index",
         expected="blocked")

    out = {"run": RUN, "setup": info, "ui": ui_notes, "stored_policies": stored, "tools_list": lists, "calls": results}
    with open(os.path.join(OUT_DIR, "results.json"), "w") as f:
        json.dump(out, f, indent=2)
    print(f"[run{RUN}] wrote {len(results)} calls", flush=True)


if __name__ == "__main__":
    main()

