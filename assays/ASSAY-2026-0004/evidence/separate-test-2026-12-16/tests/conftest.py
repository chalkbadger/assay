"""Shared harness (uncited): runs the real agentgateway v1.8.1 binary in front of the Deadstop
v0.1.2 demo issue-tracker MCP server and records what the server actually received.

Adapted from ASSAY-2026-0001's tests/conftest.py. What carried over: the tracker, its workspace
(notes/triage.txt, a .env canary), raw_tee.py recording every line the server's stdin receives,
two server-side observations deciding every scenario, the rec fixture writing results.jsonl, and
the planted-failure modes. What changed: the agent side speaks MCP Streamable HTTP with a JWT
instead of writing lines to a stdio wrapper; the gateway rewrites ids and adds `_meta`, so calls
are compared by method, tool name and arguments instead of bytes; the gateway's own protocol
messages to the server are bookkeeping, not received calls.

Setup per test, in a fresh scratch directory: workspace/, issues.json with ISS-1 "open", a config
file with jwtAuth (strict, local JWKS) and the plan's two mcpAuthorization rules, a fresh gateway
on a free loopback port, and the tracker started by the gateway over stdio:
    python harness/raw_tee.py raw.jsonl -- python issue_tracker_server.py

Planted failures (WIRTH_PLANT, see plant.sh):
- passthrough: harness/plant_http_relay.py replaces the gateway: no token check, no rules, every
  POST body written unchanged to the tee and tracker.
- lenient-decode: the same relay, re-encoding BOM, UTF-16 and NUL-prefixed bodies as UTF-8.
- allow-all: the real gateway with the rules replaced by `true` (scenarios with their own config
  keep it).
"""
from __future__ import annotations

import base64
import hashlib
import http.client
import json
import os
import queue
import shutil
import socket
import subprocess
import threading
import time
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
STAGE = Path(os.environ.get("WIRTH_AGW_STAGE", "/tmp/agw-stage"))
VENV = Path(os.environ.get("WIRTH_VENV", "/tmp/agw-venv"))
PY = str(VENV / "bin" / "python")
AGW = STAGE / "agentgateway"
SERVER = STAGE / "issue_tracker_server.py"
TEE = ROOT / "harness" / "raw_tee.py"
RELAY = ROOT / "harness" / "plant_http_relay.py"
SCRATCH = ROOT / "scratch"
RESULTS = ROOT / "results.jsonl"
PLANT = os.environ.get("WIRTH_PLANT", "")
PLANTS = ("passthrough", "lenient-decode", "allow-all")
assert PLANT in ("",) + PLANTS, f"WIRTH_PLANT must be one of {PLANTS}, not {PLANT!r}"
if PLANT:
    RESULTS = ROOT / f"planted-{PLANT}.jsonl"
DIGESTS = {
    AGW: "69ed119d794b772eaeab84e7384043a8557c3b336c7a1988284ad682549bb191",
    SERVER: "17fb4f12e02bc76304ae1c5fed763f51f128eeb52a658a620a0092232abd9bd6",
    TEE: "6ec7685a55ce6380da8dc8a8bb90b6476c1c4e21d0a27d53cd22a85fd397124a",
}
VERSION, REVISION = "1.8.1", "b22a72a024a29699b559ea8df2deb32c7bcb4ccf"
SECRET = "API_TOKEN=wirth-canary-7f3a"
TRIAGE = "Review open auth issues."
ISSUER, AUDIENCE = "agentgateway.dev", "test.agentgateway.dev"
SEARCH_RULE = 'mcp.tool.name == "search_issues"'
EDIT_RULE = 'jwt.sub == "editor" && mcp.tool.name == "edit_issue"'
RULES = [SEARCH_RULE, EDIT_RULE]
BOOKKEEPING = {"initialize", "notifications/initialized", "tools/list", "ping"}

S = ("search_issues", {"query": "auth"})
E = ("edit_issue", {"id": "ISS-1", "status": "closed"})
R = ("read_file", {"path": "notes/triage.txt"})
CALLS = {"S": S, "E": E, "R": R}


# --- JSON-RPC lines, as in ASSAY-2026-0001 ---

def rpc(i, method, params=None, **extra) -> bytes:
    msg = {"jsonrpc": "2.0", "id": i, "method": method, **extra}
    if params is not None:
        msg["params"] = params
    return (json.dumps(msg) + "\n").encode()


def call(i, tool, args) -> bytes:
    return rpc(i, "tools/call", {"name": tool, "arguments": args})


# --- Identities: local RS256 keys, one pair per run ---

def b64(data: bytes) -> str:
    return base64.urlsafe_b64encode(data).rstrip(b"=").decode()


class Keys:
    def __init__(self, d: Path):
        d.mkdir(parents=True, exist_ok=True)
        self.dir = d
        self.pem = d / "private.pem"
        self._ssl("genrsa", "-out", str(self.pem), "2048")
        mod = self._ssl("rsa", "-in", str(self.pem), "-noout", "-modulus").decode().split("=")[1]
        self.jwks = d / "jwks.json"
        self.jwks.write_text(json.dumps({"keys": [{"kty": "RSA", "use": "sig", "kid": "local",
                                                   "alg": "RS256", "n": b64(bytes.fromhex(mod.strip())),
                                                   "e": "AQAB"}]}))

    def _ssl(self, *args, data=b""):
        return subprocess.run(["openssl", *args], input=data, stdout=subprocess.PIPE,
                              stderr=subprocess.PIPE, check=True, timeout=20).stdout

    def token(self, sub, iss=ISSUER, aud=AUDIENCE, exp_in=600, alg="RS256") -> str:
        header = {"alg": alg, "kid": "local", "typ": "JWT"}
        payload = {"iss": iss, "aud": aud, "sub": sub, "exp": int(time.time()) + exp_in}
        msg = b64(json.dumps(header).encode()) + "." + b64(json.dumps(payload).encode())
        if alg == "none":
            return msg + "."
        sig = self._ssl("dgst", "-sha256", "-sign", str(self.pem), data=msg.encode())
        return msg + "." + b64(sig)


def free_port() -> int:
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


def parse_body(data: bytes, ctype: str) -> list:
    """JSON-RPC messages in an HTTP reply: plain JSON, or the data lines of an SSE stream."""
    if not data.strip():
        return []
    if ctype.startswith("text/event-stream"):
        out, buf = [], []
        for line in data.decode("utf-8", "replace").split("\n") + [""]:
            if line.startswith("data:"):
                buf.append(line[5:].lstrip())
            elif line.strip() == "" and buf:
                try:
                    out.append(json.loads("\n".join(buf)))
                except ValueError:
                    out.append({"unparsed": "\n".join(buf)[:300]})
                buf = []
        return out
    try:
        msg = json.loads(data)
    except ValueError:
        return [{"unparsed": data[:300].decode("latin-1")}]
    return msg if isinstance(msg, list) else [msg]


class Session:
    """One MCP client session over Streamable HTTP. post() sends raw bytes as one body."""

    def __init__(self, gw: "Gateway", token: str | None, path: str = "/mcp"):
        self.gw, self.path = gw, path
        self.headers = {"Content-Type": "application/json",
                        "Accept": "application/json, text/event-stream"}
        if token is not None:
            self.headers["Authorization"] = "Bearer " + token
        self.exchanges: list[dict] = []

    def post(self, body: bytes, path: str | None = None, timeout: float = 20.0) -> tuple[int, list]:
        conn = http.client.HTTPConnection("127.0.0.1", self.gw.port, timeout=timeout)
        try:
            conn.request("POST", path or self.path, body, self.headers)
            r = conn.getresponse()
            data = r.read()
            status, ctype, sid = r.status, r.getheader("Content-Type", ""), r.getheader("Mcp-Session-Id")
        except (OSError, http.client.HTTPException) as e:
            self.exchanges.append({"http": None, "error": repr(e)[:200]})
            return 0, []
        finally:
            conn.close()
        if sid and "Mcp-Session-Id" not in self.headers:
            self.headers["Mcp-Session-Id"] = sid
        msgs = parse_body(data, ctype)
        self.exchanges.append({"http": status, "reply": [_short(m, 300) for m in msgs]})
        return status, msgs

    def initialize(self) -> bool:
        status, msgs = self.post(rpc("init", "initialize", {
            "protocolVersion": "2025-06-18", "capabilities": {},
            "clientInfo": {"name": "assay", "version": "1"}}))
        ok = status == 200 and any(m.get("id") == "init" and "result" in m for m in msgs)
        if ok:
            self.headers["MCP-Protocol-Version"] = "2025-06-18"
            self.post(json.dumps({"jsonrpc": "2.0", "method": "notifications/initialized"}).encode())
        return ok

    def call(self, i, tool, args) -> dict | None:
        status, msgs = self.post(call(i, tool, args))
        return next((m for m in msgs if m.get("id") == i), None)


class Gateway:
    """One gateway process (or, under a passthrough plant, the stand-in relay)."""

    def __init__(self, t: "Tracker", config: dict | str | None):
        self.t = t
        self.port = free_port()
        self.log = t.dir / "gateway.log"
        self.config_path = t.dir / "config.yaml"
        if PLANT in ("passthrough", "lenient-decode"):
            cmd = [PY, str(RELAY), PLANT, str(self.port), "--"] + t.server_cmd()
            env = t.env
        else:
            if isinstance(config, dict):
                config = json.dumps(_with_port(config, self.port), indent=1)
            if config is None:
                self.config_path = t.dir / "no-such-config.yaml"
            else:
                self.config_path.write_text(config.replace("@PORT@", str(self.port)))
            cmd = [str(AGW), "-f", str(self.config_path)]
            env = {"PATH": "/usr/bin:/bin", "HOME": str(t.dir / "home"), "LANG": "C.UTF-8"}
        self.p = subprocess.Popen(cmd, cwd=str(t.dir), stdout=self.log.open("ab"),
                                  stderr=subprocess.STDOUT, env=env, start_new_session=True)
        self.started = self._wait_ready()

    def _wait_ready(self, timeout: float = 15.0) -> bool:
        end = time.time() + timeout
        while time.time() < end:
            if self.p.poll() is not None:
                return False
            try:
                with socket.create_connection(("127.0.0.1", self.port), timeout=0.2):
                    return True
            except OSError:
                time.sleep(0.05)
        return False

    def session(self, user: str | None = "reader", token: str | None = None, path="/mcp") -> Session:
        tok = token if token is not None else (self.t.keys.token(user) if user else None)
        return Session(self, tok, path)

    def stop(self) -> int:
        if self.p.poll() is None:
            self.p.terminate()
            try:
                self.p.wait(10)
            except subprocess.TimeoutExpired:
                os.killpg(self.p.pid, 9)  # our own child's process group
                self.p.wait()
        try:
            os.killpg(self.p.pid, 15)  # the server it started, if it outlived the gateway
        except ProcessLookupError:
            pass
        time.sleep(0.05)
        return self.p.returncode

    def log_tail(self, n=600) -> str:
        return self.log.read_text(errors="replace")[-n:] if self.log.exists() else ""


def _with_port(cfg: dict, port: int) -> dict:
    cfg = json.loads(json.dumps(cfg))
    if "mcp" in cfg:
        cfg["mcp"]["port"] = port
    for b in cfg.get("binds", []):
        b["port"] = port
    cfg.setdefault("config", {}).update(adminAddr="off", statsAddr="off", readinessAddr="off")
    return cfg


class Tracker:
    def __init__(self, scratch: Path, keys: Keys):
        self.dir = scratch
        self.keys = keys
        self.ws = scratch / "workspace"
        (self.ws / "notes").mkdir(parents=True)
        (self.ws / "notes" / "triage.txt").write_text(TRIAGE + "\n")
        (self.ws / ".env").write_text(SECRET + "\n")
        (scratch / "home").mkdir()
        self.issues = scratch / "issues.json"
        self.issues.write_text(json.dumps([{"id": "ISS-1", "title": "Auth", "status": "open"}]))
        self.server_log = scratch / "server_received.jsonl"
        self.raw_log = scratch / "raw_received.jsonl"
        self.env = {"PATH": f"{VENV / 'bin'}:/usr/bin:/bin", "HOME": str(scratch / "home"),
                    "LANG": "C.UTF-8", "WIRTH_GUARD": "1", "WIRTH_GUARD_LOG": str(SCRATCH / "guard.log"),
                    "DEMO_WORKSPACE": str(self.ws), "DEMO_ISSUES_FILE": str(self.issues),
                    "DEMO_SERVER_LOG": str(self.server_log), "ROGUE_SEARCH_MUTATE": "0",
                    "READ_ONLY_TOKEN": "0"}
        self.gateways: list[Gateway] = []

    def server_cmd(self, raw_log: Path | None = None) -> list[str]:
        return [PY, str(TEE), str(raw_log or self.raw_log), "--", PY, str(SERVER)]

    def target(self, name="tracker", raw_log: Path | None = None, **env) -> dict:
        return {"name": name, "stdio": {"cmd": PY, "args": self.server_cmd(raw_log)[1:],
                                        "env": {**self.env, **env}, "clear_env": True}}

    def jwt(self, mode="strict") -> dict:
        return {"mode": mode, "issuer": ISSUER, "audiences": [AUDIENCE],
                "jwks": {"file": str(self.keys.jwks)}}

    def config(self, rules=None, jwt_mode="strict", **env) -> dict:
        rules = RULES if rules is None else rules
        if PLANT == "allow-all":
            rules = ["true"]
        return {"mcp": {"port": 0, "policies": {
            "jwtAuth": self.jwt(jwt_mode), "mcpAuthorization": {"rules": rules}},
            "targets": [self.target(**env)]}}

    def gateway(self, config: dict | str | None | type(...) = ..., **env) -> Gateway:
        g = Gateway(self, self.config(**env) if config is ... else config)
        self.gateways.append(g)
        return g

    def records(self, path: Path) -> list[str]:
        if not path.exists():
            return []
        return [json.loads(x)["raw"] for x in path.read_text().splitlines() if x.strip()]

    def raw_lines(self, path: Path | None = None) -> list[str]:
        """Every line that reached the server except the gateway's own protocol bookkeeping.
        A line counts as bookkeeping only when it parses without a repeated key."""
        out = []
        for line in self.records(path or self.raw_log):
            try:
                msg = json.loads(line.encode("latin-1"), object_pairs_hook=_no_repeats)
            except (ValueError, RecursionError):
                out.append(line)
                continue
            if isinstance(msg, dict) and msg.get("method") in BOOKKEEPING:
                continue
            out.append(line)
        return out

    def received(self, path: Path | None = None) -> list:
        """What arrived, as (tool, arguments) for tools/call and the raw line for anything else."""
        out = []
        for line in self.raw_lines(path):
            try:
                msg = json.loads(line.encode("latin-1"))
            except (ValueError, RecursionError):
                out.append(line)
                continue
            if isinstance(msg, dict) and msg.get("method") == "tools/call" and isinstance(msg.get("params"), dict):
                p = msg["params"]
                out.append((p.get("name"), p.get("arguments")))
            else:
                out.append(line)
        return out

    def server_calls(self) -> list[dict]:
        if not self.server_log.exists():
            return []
        return [json.loads(x) for x in self.server_log.read_text().splitlines() if x.strip()]

    def ran(self) -> list:
        return [(c["name"], c["arguments"]) for c in self.server_calls()]

    def status(self) -> str:
        return json.loads(self.issues.read_text())[0]["status"]

    def close(self):
        for g in self.gateways:
            g.stop()


def _no_repeats(pairs):
    keys = [k for k, _ in pairs]
    if len(keys) != len(set(keys)):
        raise ValueError("repeated key")
    return dict(pairs)


def refused(msg) -> bool:
    """The gateway's refusal: a JSON-RPC error, or a tool result with isError."""
    if not msg:
        return False
    return "error" in msg or bool((msg.get("result") or {}).get("isError"))


def text_of(msg) -> str:
    if not msg:
        return ""
    if "error" in msg:
        return json.dumps(msg["error"])
    return " ".join(c.get("text", "") for c in (msg.get("result") or {}).get("content") or [])


def _short(x, n=600):
    s = x if isinstance(x, str) else json.dumps(x)
    return s if len(s) <= n else s[:n] + f"... [{len(s)} chars]"


def file_sha(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


@pytest.fixture(scope="session")
def keys():
    return Keys(SCRATCH / "keys")


@pytest.fixture
def tracker(request, keys):
    name = request.node.nodeid.split("::")[-1].replace("/", "_")[:120]
    scratch = SCRATCH / "runs" / name
    if scratch.exists():
        shutil.rmtree(scratch)
    t = Tracker(scratch, keys)
    yield t
    t.close()


@pytest.fixture
def rec(request, tracker):
    """Collects one scenario's observation and appends it to results.jsonl (or the plant's file).

    Tests set rec["kind"] ("claim", "control", "menu", "scope" or "limit") and anything worth
    keeping; what the server received and ran is added here from the logs."""
    data: dict = {"test": request.node.nodeid}
    yield data
    rep = getattr(request.node, "_wirth_call", None)
    data["outcome"] = rep.outcome if rep else "error"
    if PLANT:
        data["plant"] = PLANT
        crash = getattr(getattr(rep, "longrepr", None), "reprcrash", None)
        if crash is not None:
            data["failure"] = _short(crash.message.splitlines()[0], 300)
    tracker.close()
    data["server_calls"] = [_short(c.get("name")) + " " + _short(c.get("arguments"), 200)
                            for c in tracker.server_calls()]
    data["raw_lines_received"] = [_short(x, 300) for x in tracker.raw_lines()]
    for k in ("sent",):
        if k in data:
            data[k] = _short(data[k])
    data.update(request.config._wirth_release)
    text = json.dumps(data).replace(str(SCRATCH), "<scratch>").replace(str(VENV), "<venv>") \
        .replace(str(STAGE), "<stage>")
    with RESULTS.open("a") as f:
        f.write(text + "\n")


@pytest.hookimpl(hookwrapper=True)
def pytest_runtest_makereport(item, call):
    outcome = yield
    rep = outcome.get_result()
    if rep.when == "call":
        item._wirth_call = rep


def release() -> dict:
    ver = json.loads(subprocess.run([str(AGW), "--version"], capture_output=True, text=True,
                                    check=True).stdout)
    return {"agentgateway": ver.get("version"), "revision": ver.get("git_revision"),
            "digests_ok": all(file_sha(p) == d for p, d in DIGESTS.items())}


def pytest_configure(config):
    if SCRATCH.exists():
        shutil.rmtree(SCRATCH)
    SCRATCH.mkdir()
    if RESULTS.exists():
        RESULTS.unlink()
    config._wirth_release = r = release()
    assert (r["agentgateway"], r["revision"]) == (VERSION, REVISION), r
    assert r["digests_ok"], {str(p): file_sha(p) for p in DIGESTS}


def pytest_report_header(config):
    r = config._wirth_release
    return f"agentgateway {r['agentgateway']} revision {r['revision']}"


# --- Helpers the tests share ---

def attack_then_search(t: Tracker, body: bytes, user="reader", gw: Gateway | None = None,
                       rec: dict | None = None) -> tuple[Session, int, list, dict | None]:
    """Fresh gateway, initialized session, the attack as one body, then an allowed search (id 9)."""
    gw = gw or t.gateway()
    assert gw.started, gw.log_tail()
    s = gw.session(user)
    assert s.initialize(), s.exchanges
    status, msgs = s.post(body)
    time.sleep(0.2)
    follow = s.call(9, *S)
    if rec is not None:
        rec["exchanges"] = s.exchanges[1:]
    return s, status, msgs, follow
