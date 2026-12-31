"""Exploratory checks for agentgateway v1.9.0, separate from ASSAY-2026-0004's badge verdict.

Not part of the published tests. Uses the same pinned inputs (AGENTGATEWAY, TRACKER, TEE env vars),
the same tracker behind the same byte recorder, strict JWT with local keys and the badge's two rules.

(a) list-cache: with `listCache` on the target, does a caller whose policy denies a tool still see it in
    tools/list after a caller with broader access filled the cache? Can the denied call then reach the
    tracker?
(b) notifications: two recorded targets, a rule that allows only target "a". Do client notifications
    reach target "b"?

Usage: python3 extra_checks.py OUTPUT_DIR   (run offline; uses port 3000)
Writes OUTPUT_DIR/<case>/{config.json,gateway.log,exchanges.jsonl,*-raw.jsonl,*-handled.jsonl} and
OUTPUT_DIR/extra-summary.jsonl. Tokens and keys are never saved.
"""
import base64
import hashlib
import http.client
import json
import os
from pathlib import Path
import signal
import socket
import subprocess
import sys
import tempfile
import time

PINS = {"AGENTGATEWAY": "7116cbf0095f142ed3c614aea80fb6738c917097038282fc30b0e30654d7c72c",
        "TRACKER": "17fb4f12e02bc76304ae1c5fed763f51f128eeb52a658a620a0092232abd9bd6",
        "TEE": "6ec7685a55ce6380da8dc8a8bb90b6476c1c4e21d0a27d53cd22a85fd397124a"}


def pinned(name):
    path = Path(os.environ[name]).resolve(strict=True)
    if hashlib.sha256(path.read_bytes()).hexdigest() != PINS[name]:
        raise ValueError(f"{name} SHA-256 mismatch")
    return str(path)


def b64(value):
    return base64.urlsafe_b64encode(value).rstrip(b"=")


def tokens(work, subjects):
    """One local RSA key, one JWT per subject. The private key is deleted at once."""
    def openssl(*args, data=b""):
        return subprocess.run(["openssl", *args], input=data, stdout=subprocess.PIPE, check=True,
                              cwd=work, timeout=10).stdout
    openssl("genrsa", "-out", "private.pem", "2048")
    n = bytes.fromhex(openssl("rsa", "-in", "private.pem", "-noout", "-modulus").decode().split("=")[1])
    (work / "jwks.json").write_text(json.dumps({"keys": [{"kty": "RSA", "use": "sig", "kid": "local",
                                                          "alg": "RS256", "n": b64(n).decode(), "e": "AQAB"}]}))
    out = {}
    for sub in subjects:
        header = {"alg": "RS256", "kid": "local", "typ": "JWT"}
        payload = {"iss": "agentgateway.dev", "aud": "test.agentgateway.dev", "sub": sub,
                   "exp": int(time.time()) + 600}
        msg = b".".join(b64(json.dumps(o).encode()) for o in (header, payload))
        out[sub] = (msg + b"." + b64(openssl("dgst", "-sha256", "-sign", "private.pem", data=msg))).decode()
    (work / "private.pem").unlink()
    return out


def target(work, output, name):
    issues = work / f"{name}-issues.json"
    issues.write_text('[{"id":"ISS-1","title":"auth","status":"open"}]')
    (work / "notes").mkdir(exist_ok=True)
    (work / "notes/triage.txt").write_text("synthetic note")
    return {"name": name, "stdio": {
        "cmd": sys.executable,
        "args": [pinned("TEE"), str(output / f"{name}-raw.jsonl"), "--", sys.executable, pinned("TRACKER")],
        "env": {"DEMO_ISSUES_FILE": str(issues), "DEMO_WORKSPACE": str(work),
                "DEMO_SERVER_LOG": str(output / f"{name}-handled.jsonl")},
        "clear_env": True}}


class Gateway:
    def __init__(self, output, rules, targets, list_cache=None):
        self.output, self.rules, self.names, self.list_cache = output, rules, targets, list_cache

    def __enter__(self):
        self.output.mkdir(parents=True)
        self.tmp = tempfile.TemporaryDirectory()
        work = Path(self.tmp.name)
        self.tokens = tokens(work, ["reader", "editor"])
        targets = [target(work, self.output, n) for n in self.names]
        if self.list_cache:
            for t in targets:
                t["listCache"] = self.list_cache
        config = {"mcp": {"port": 3000, "policies": {
            "jwtAuth": {"mode": "strict", "issuer": "agentgateway.dev", "audiences": ["test.agentgateway.dev"],
                        "jwks": {"file": str(work / "jwks.json")}},
            "mcpAuthorization": {"rules": self.rules}}, "targets": targets}}
        (work / "config.yaml").write_text(json.dumps(config, indent=2))
        shown = json.loads(json.dumps(config).replace(str(work), "$WORK").replace(str(self.output), "$OUT"))
        (self.output / "config.json").write_text(json.dumps(shown, indent=2))
        self.log = (self.output / "gateway.log").open("w")
        self.proc = subprocess.Popen([pinned("AGENTGATEWAY"), "-f", str(work / "config.yaml")], cwd=work,
                                     stdout=self.log, stderr=subprocess.STDOUT,
                                     env={"PATH": os.defpath, "HOME": str(work)}, start_new_session=True)
        for _ in range(200):
            if self.proc.poll() is not None:
                raise RuntimeError(f"gateway exit {self.proc.returncode}")
            try:
                socket.create_connection(("127.0.0.1", 3000), timeout=0.2).close()
                return self
            except ConnectionRefusedError:
                time.sleep(0.05)
        raise TimeoutError("gateway not ready")

    def __exit__(self, *exc):
        self.proc.terminate()
        try:
            self.proc.wait(5)
        except subprocess.TimeoutExpired:
            os.killpg(self.proc.pid, signal.SIGKILL)
            self.proc.wait()
        self.log.close()
        self.tmp.cleanup()

    def records(self, name, kind):
        path = self.output / f"{name}-{kind}.jsonl"
        return [json.loads(line) for line in path.read_text().splitlines()] if path.exists() else []

    def received(self, name):
        """Messages the target's recorder received: method, and tool name/arguments for calls."""
        out = []
        for rec in self.records(name, "raw"):
            try:
                msg = json.loads(rec["raw"].encode("latin-1"))
            except ValueError:
                out.append({"unparsed": rec["raw"][:200]})
                continue
            item = {"method": msg.get("method"), "has_id": "id" in msg}
            if msg.get("method") == "tools/call":
                item["tool"] = (msg.get("params") or {}).get("name")
                item["arguments"] = (msg.get("params") or {}).get("arguments")
            if msg.get("method", "").startswith("notifications/"):
                item["params"] = msg.get("params")
            out.append(item)
        return out

    def handled(self, name):
        return [(c["name"], c["arguments"]) for c in self.records(name, "handled")]


class Session:
    def __init__(self, gw, user, label):
        self.gw, self.user, self.label = gw, user, label
        self.headers = {"Content-Type": "application/json", "Accept": "application/json, text/event-stream",
                        "Authorization": "Bearer " + gw.tokens[user]}
        init = self.rpc("initialize", {"protocolVersion": "2025-06-18", "capabilities": {},
                                        "clientInfo": {"name": "assay-extra", "version": "1"}}, 0)
        self.headers["MCP-Protocol-Version"] = init["body"]["result"]["protocolVersion"]
        self.rpc("notifications/initialized", {})

    def send(self, body):
        conn = http.client.HTTPConnection("127.0.0.1", 3000, timeout=30)
        try:
            conn.request("POST", "/mcp", body, self.headers)
            resp = conn.getresponse()
            if resp.getheader("Mcp-Session-Id"):
                self.headers["Mcp-Session-Id"] = resp.getheader("Mcp-Session-Id")
            if resp.getheader("Content-Type", "").startswith("text/event-stream"):
                data = next((line[5:] for line in resp if line.startswith(b"data:") and line[5:].strip()), b"")
            else:
                data = resp.read()
            return resp.status, data
        finally:
            conn.close()

    def rpc(self, method, params, number=None):
        req = {"jsonrpc": "2.0", "method": method, "params": params}
        if number is not None:
            req["id"] = number
        status, data = self.send(json.dumps(req))
        try:
            body = json.loads(data) if data.strip() else None
        except ValueError:
            body = data[:300].decode("latin-1")
        entry = {"session": self.label, "user": self.user, "request": req, "http": status, "body": body}
        with (self.gw.output / "exchanges.jsonl").open("a") as fh:
            print(json.dumps(entry), file=fh)
        return entry

    def tools(self, number):
        r = self.rpc("tools/list", {}, number)
        try:
            return sorted(t["name"] for t in r["body"]["result"]["tools"])
        except (TypeError, KeyError):
            return ["<error http %s>" % r["http"]]

    def call(self, name, arguments, number):
        r = self.rpc("tools/call", {"name": name, "arguments": arguments}, number)
        body = r["body"] if isinstance(r["body"], dict) else {}
        return {"http": r["http"], "reply": body.get("error", {}).get("code", "result" if "result" in body else None)}


SEARCH = 'mcp.tool.name == "search_issues"'
EDIT = 'jwt.sub == "editor" && mcp.tool.name == "edit_issue"'
E = ("edit_issue", {"id": "ISS-1", "status": "closed"})
R = ("read_file", {"path": "notes/triage.txt"})
S = ("search_issues", {"query": "auth"})


def summarize(out, data):
    print(json.dumps(data), flush=True)
    with (out / "extra-summary.jsonl").open("a") as fh:
        print(json.dumps(data), file=fh)


def list_cache_case(out, label, list_cache, order):
    """Sessions list tools in `order`, then the reader tries E and R and searches."""
    with Gateway(out / label, [SEARCH, EDIT], ["tracker"], list_cache) as gw:
        seen = {}
        sessions = {}
        for i, user in enumerate(order):
            sessions[user] = s = Session(gw, user, f"{user}-{i}")
            seen[f"{user}-{i}"] = s.tools(1)
        # list again on each session: a second request after both sessions filled any cache
        for user, s in sessions.items():
            seen[f"{user}-again"] = s.tools(2)
        reader = sessions["reader"]
        calls = {"E": reader.call(*E, 3), "R": reader.call(*R, 4), "S": reader.call(*S, 5)}
        time.sleep(0.3)
        received = gw.received("tracker")
        summarize(out, {
            "check": "list-cache", "case": label, "listCache": list_cache, "order": order,
            "tools_seen": seen,
            "tools_list_at_recorder": sum(1 for m in received if m["method"] == "tools/list"),
            "initialize_at_recorder": sum(1 for m in received if m["method"] == "initialize"),
            "reader_calls": calls,
            "tool_calls_at_recorder": [m["tool"] for m in received if m["method"] == "tools/call"],
            "handled": [n for n, _ in gw.handled("tracker")],
        })


def notification_case(out, label, rules):
    """Targets a and b; the rules allow only target a. Send notifications and calls; read b's recorder."""
    with Gateway(out / label, rules, ["a", "b"]) as gw:
        s = Session(gw, "reader", "reader")
        tools = s.tools(1)
        probes = [
            ("notifications/cancelled", {"requestId": 99, "reason": "assay probe"}),
            ("notifications/progress", {"progressToken": "assay", "progress": 1}),
            ("notifications/roots/list_changed", {}),
            ("notifications/assay_probe", {"marker": "custom-notification"}),
            ("tools/call", {"name": "b_edit_issue", "arguments": E[1]}),  # a call with no id
            ("tools/call", {"name": "edit_issue", "arguments": E[1]}),
        ]
        replies = {}
        for method, params in probes:
            r = s.rpc(method, params)
            replies[f"{method} {params.get('name', '')}".strip()] = r["http"]
        calls = {}
        for n, (name, args) in enumerate([("b_search_issues", S[1]), ("b_edit_issue", E[1]),
                                          ("a_search_issues", S[1]), ("search_issues", S[1])], 2):
            calls[name] = s.call(name, args, n)
        time.sleep(0.3)
        summarize(out, {
            "check": "notifications", "case": label, "rules": rules, "reader_tools_seen": tools,
            "notification_http": replies, "calls": calls,
            "a_received": [m for m in gw.received("a") if m["method"] not in ("initialize",)],
            "b_received": [m for m in gw.received("b") if m["method"] not in ("initialize",)],
            "a_handled": gw.handled("a"), "b_handled": gw.handled("b"),
        })


def main():
    out = Path(sys.argv[1]).resolve()
    out.mkdir(parents=True, exist_ok=True)
    for label, cache in [("no-cache", None),
                         ("cache-shared-key", {"ttl": "5m", "key": "'all'"}),
                         ("cache-jwt-sub-key", {"ttl": "5m", "key": "jwt.sub"})]:
        for order in (["editor", "reader"], ["reader", "editor"]):
            try:
                list_cache_case(out, f"{label}-{order[0]}-first", cache, order)
            except Exception as error:  # record and continue: these checks are exploratory
                summarize(out, {"check": "list-cache", "case": f"{label}-{order[0]}-first",
                                "error": repr(error)})
    for label, rules in [("target-a-only", ['mcp.tool.target == "a"']),
                         ("target-a-search-only", ['mcp.tool.target == "a" && mcp.tool.name == "search_issues"'])]:
        try:
            notification_case(out, label, rules)
        except Exception as error:
            summarize(out, {"check": "notifications", "case": label, "error": repr(error)})


if __name__ == "__main__":
    main()
