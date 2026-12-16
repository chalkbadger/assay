"""Shared harness (uncited): drives a Composio session whose policy restricts one tool of an app
we control, and records what the app actually received. Adapted from ASSAY-2026-0001's conftest.

The app is harness/tracker_app.py (an issue-tracker MCP server over HTTP) behind
harness/http_tee.py, which logs every request that reaches the app, byte for byte, before
passing it on. Composio reaches it as a Custom MCP toolkit (docs.composio.dev/docs/
extending-sessions/custom-mcp): its mcp_url is our recorder.

Two observations decide each scenario, both on the app's side:
- server_calls(): the app's own log, one entry per tool call it ran (edit_issue's effect);
- arrived(nonce): every request that reached the app at all, searched for the nonce that only
  the restricted call carries.
Composio's reply is recorded but never decides a verdict alone.

Backends (WIRTH_BACKEND):
- stub (default): harness/stub_backend.py on localhost stands in for Composio's hosted backend;
  the app is reached at http://127.0.0.1. Offline. With STUB_PLANT set, the stand-in carries a
  planted failure (see stub_backend.py) and outcomes go to planted-stub-<plant>.jsonl.
- live: backend.composio.dev with COMPOSIO_API_KEY (a project key, ak_...); the recorder is
  published at a public HTTPS URL by a cloudflared quick tunnel. Not run yet (see README).

WIRTH_PLANT=allow-all (either backend): every session is created with the toolkit allowed and no
tool, tag or toolkit filter, so each restricted call should get through and each claim scenario
fail. Outcomes go to planted-<backend>-allow-all.jsonl.
"""
from __future__ import annotations

import json
import os
import re
import shutil
import socket
import subprocess
import sys
import time
import uuid
from pathlib import Path

import httpx
import pytest

ROOT = Path(__file__).resolve().parents[1]
H = ROOT / "harness"
SCRATCH = ROOT / "scratch"
PY = sys.executable
BACKEND = os.environ.get("WIRTH_BACKEND", "stub")
PLANT = os.environ.get("WIRTH_PLANT", "")
STUB_PLANT = os.environ.get("STUB_PLANT", "")
RUN_LABEL = os.environ.get("WIRTH_RUN_LABEL", "")
assert BACKEND in ("stub", "live"), BACKEND
assert PLANT in ("", "allow-all"), PLANT
assert not (STUB_PLANT and BACKEND != "stub"), "STUB_PLANT needs the stub backend"
SDK_VERSION = "0.36.2"
SETTLE = 4.0 if BACKEND == "live" else 0.3   # wait for late deliveries after each restricted call

if PLANT:
    RESULTS = ROOT / f"planted-{BACKEND}-{PLANT}.jsonl"
elif STUB_PLANT:
    RESULTS = ROOT / f"planted-stub-{STUB_PLANT}.jsonl"
else:
    RESULTS = ROOT / (f"results-{BACKEND}{('-' + RUN_LABEL) if RUN_LABEL else ''}.jsonl")
DENIED_NONCES: list[str] = []


def free_port() -> int:
    s = socket.socket()
    s.bind(("127.0.0.1", 0))
    p = s.getsockname()[1]
    s.close()
    return p


def wait_port(port, timeout=10):
    end = time.time() + timeout
    while time.time() < end:
        try:
            socket.create_connection(("127.0.0.1", port), 0.2).close()
            return
        except OSError:
            time.sleep(0.05)
    raise RuntimeError(f"port {port} never opened")


class World:
    """One run: the app, its recorder, the backend, and the Custom MCP toolkit."""

    def __init__(self):
        SCRATCH.mkdir(exist_ok=True)
        self.dir = SCRATCH
        self.issues = SCRATCH / "issues.json"
        self.issues.write_text(json.dumps([{"id": "ISS-1", "title": "Auth", "status": "open"}]))
        self.server_log = SCRATCH / "server_ran.jsonl"
        self.raw_log = SCRATCH / "raw_received.jsonl"
        self.reject_flag = SCRATCH / "reject-all"
        self.procs = []
        app_port = free_port()
        tee_port = int(os.environ.get("WIRTH_TEE_PORT") or 0) or free_port()
        env = {**os.environ, "TRACKER_REJECT_FLAG": str(self.reject_flag)}
        self.procs.append(subprocess.Popen([PY, str(H / "tracker_app.py"), str(app_port), str(self.issues),
                                            str(self.server_log)], env=env))
        self.procs.append(subprocess.Popen([PY, str(H / "http_tee.py"), str(tee_port), str(app_port),
                                            str(self.raw_log)]))
        wait_port(app_port), wait_port(tee_port)
        time.sleep(0.5)
        assert all(p.poll() is None for p in self.procs), "the app or its recorder exited (port in use?)"
        self.run_id = uuid.uuid4().hex[:6]
        self.user_id = f"assay-{self.run_id}"
        if BACKEND == "stub":
            sp = free_port()
            self.procs.append(subprocess.Popen([PY, str(H / "stub_backend.py"), str(sp)],
                                               env={**os.environ, "STUB_PLANT": STUB_PLANT}))
            wait_port(sp)
            self.base_url, self.api_key = f"http://127.0.0.1:{sp}", "stub-key"
            self.app_url = f"http://127.0.0.1:{tee_port}"
        else:
            self.base_url, self.api_key = "https://backend.composio.dev", os.environ["COMPOSIO_API_KEY"]
            # Public address for the recorder. WIRTH_APP_URL + WIRTH_APP_COOKIE: a shared Blob preview
            # of this computer, which admits a request only with its share cookies, so the toolkit
            # sends them as an API-key header (setup change, see README). Otherwise a cloudflared tunnel.
            self.app_url = os.environ.get("WIRTH_APP_URL") or self._tunnel(tee_port)
        self.http = httpx.Client(base_url=self.base_url, headers={"x-api-key": self.api_key}, timeout=60)
        from composio import Composio
        self.composio = Composio(api_key=self.api_key, base_url=self.base_url)
        cookie = os.environ.get("WIRTH_APP_COOKIE", "") if BACKEND == "live" else ""
        auth = [{"mode": "API_KEY", "headers": {"Cookie": "{{generic_api_key}}"}}] if cookie else [{"mode": "NO_AUTH"}]
        r = self.http.post("/api/v3.1/custom/toolkits", json={
            "name": f"Assay Tracker {self.run_id}", "mcp_url": f"{self.app_url}/mcp",
            "auth_schemes": auth, "user_id": "all"})
        r.raise_for_status()
        self.tk = r.json()["slug"]
        if cookie:
            ac = self.http.post("/api/v3.1/auth_configs", json={"toolkit": {"slug": self.tk}, "auth_config": {
                "type": "use_custom_auth", "authScheme": "API_KEY", "is_enabled_for_tool_router": True,
                "name": f"assay-{self.run_id}"}})
            ac.raise_for_status()
            ca = self.http.post("/api/v3.1/connected_accounts", json={
                "auth_config": {"id": ac.json()["auth_config"]["id"]},
                "connection": {"user_id": self.user_id, "state": {"authScheme": "API_KEY", "val": {
                    "generic_api_key": cookie, "status": "ACTIVE"}}}})
            ca.raise_for_status()
            self.account = ca.json()["id"]
        self.slugs = self._tool_slugs(getattr(self, "account", None))
        self.SEARCH = next(s for s in self.slugs if s.endswith("SEARCH_ISSUES"))
        self.EDIT = next(s for s in self.slugs if s.endswith("EDIT_ISSUE"))

    def _tunnel(self, port) -> str:
        log = SCRATCH / "tunnel.log"
        self.procs.append(subprocess.Popen([os.environ.get("CLOUDFLARED", "cloudflared"), "tunnel", "--no-autoupdate",
                                            "--url", f"http://127.0.0.1:{port}"],
                                           stdout=log.open("w"), stderr=subprocess.STDOUT))
        end = time.time() + 60
        while time.time() < end:
            m = re.search(r"https://[a-z0-9-]+\.trycloudflare\.com", log.read_text())
            if m:
                url = m.group(0)
                for _ in range(60):  # wait until the public name answers through the tunnel
                    try:
                        if httpx.get(url + "/mcp", timeout=5).status_code == 405:
                            return url
                    except httpx.HTTPError:
                        pass
                    time.sleep(1)
            time.sleep(0.5)
        raise RuntimeError("tunnel never came up: " + log.read_text()[-500:])

    def _tool_slugs(self, account=None) -> list[str]:
        for _ in range(30):
            r = self.http.get("/api/v3.1/tools", params={"toolkit_slug": self.tk, "toolkit_versions": "latest"})
            items = r.json().get("items", []) if r.status_code == 200 else []
            if len(items) >= 2:
                return [i["slug"] for i in items]
            self.http.post("/api/v3.1/custom/toolkits/sync",
                           json={"slug": self.tk, **({"connected_account_id": account} if account else {})})
            time.sleep(2)
        raise RuntimeError(f"toolkit {self.tk} never listed its tools")

    # Policies, written from the docs. Each restricts edit_issue and allows search_issues,
    # except toolkit-off and toolkit-not-listed, which block the whole toolkit.
    def policy(self, shape: str) -> dict:
        tk = self.tk
        shapes = {
            "enable-list": dict(toolkits=[tk], tools={tk: {"enable": [self.SEARCH]}}),
            "disable-list": dict(toolkits=[tk], tools={tk: {"disable": [self.EDIT]}}),
            "hint-filter": dict(toolkits=[tk], tags={"disable": ["destructiveHint"]}),
            "toolkit-off": dict(toolkits={"disable": [tk]}),
            "toolkit-not-listed": dict(toolkits=["hackernews"]),
            "allow": dict(toolkits=[tk]),
        }
        p = shapes[shape]
        if PLANT == "allow-all" and shape != "allow":
            p = shapes["allow"]
        return p

    def session(self, shape: str, **extra):
        return self.composio.create(user_id=self.user_id, **self.policy(shape), **extra)

    # Observations on the app's side
    def raw(self) -> list[dict]:
        if not self.raw_log.exists():
            return []
        return [json.loads(x) for x in self.raw_log.read_text().splitlines() if x.strip()]

    def arrived(self, nonce: str) -> list[dict]:
        return [r for r in self.raw() if nonce in r["raw"] or nonce in r["path"]]

    def ran(self, nonce: str) -> list[dict]:
        if not self.server_log.exists():
            return []
        return [c for c in map(json.loads, self.server_log.read_text().splitlines()) if nonce in json.dumps(c)]

    def close(self):
        try:
            self.http.delete(f"/api/v3.1/custom/toolkits/{self.tk}")
        except Exception:
            pass
        for p in self.procs:
            p.terminate()  # our own children, by pid
        for p in self.procs:
            try:
                p.wait(5)
            except subprocess.TimeoutExpired:
                p.kill()


def nonce(kind="d") -> str:
    n = f"assay{kind}{uuid.uuid4().hex[:10]}"
    if kind == "d":
        DENIED_NONCES.append(n)
    return n


def settle():
    time.sleep(SETTLE)


def call(world, session, slug, args):
    """session.execute(); returns ("ok"|"failed"|"refused", detail)."""
    try:
        r = session.execute(slug, arguments=args)
        return r.result_type, r.model_dump(mode="json")
    except Exception as e:  # a refusal raises (400/403/404)
        return "refused", {"error": type(e).__name__, "message": str(e)[:600],
                           "status": getattr(e, "status_code", None)}


def multi(session, items):
    try:
        r = session.execute_meta("COMPOSIO_MULTI_EXECUTE_TOOL", arguments={
            "tools": [{"tool_slug": s, "arguments": a} for s, a in items],
            "sync_response_to_workbench": False})
        return r.model_dump(mode="json")
    except Exception as e:
        return {"error": type(e).__name__, "message": str(e)[:600]}


def mcp_call(session, method, params=None, i=1):
    """One JSON-RPC request to the session's MCP URL; plain JSON or SSE answers."""
    url = session.mcp.url
    headers = {**(getattr(session.mcp, "headers", None) or {}), "Content-Type": "application/json",
               "Accept": "application/json, text/event-stream"}
    if BACKEND == "live" and "x-api-key" not in {k.lower() for k in headers}:
        headers["x-api-key"] = os.environ["COMPOSIO_API_KEY"]
    msg = {"jsonrpc": "2.0", "id": i, "method": method, **({"params": params} if params is not None else {})}
    r = httpx.post(url, json=msg, headers=headers, timeout=60)
    text = r.text
    if "text/event-stream" in r.headers.get("content-type", ""):
        datas = [l[5:].strip() for l in text.splitlines() if l.startswith("data:")]
        text = datas[-1] if datas else ""
    try:
        return json.loads(text)
    except ValueError:
        return {"http_status": r.status_code, "text": text[:600]}


def dump(x):
    """SDK answers are pydantic models, except proxy_execute, which returns a dict."""
    return x.model_dump(mode="json") if hasattr(x, "model_dump") else x


def _short(x, n=800):
    s = x if isinstance(x, str) else json.dumps(x, default=str)
    return s if len(s) <= n else s[:n] + f"... [{len(s)} chars]"


@pytest.fixture(scope="session")
def world():
    w = World()
    yield w
    w.close()


@pytest.fixture
def rec(request, world):
    """Collects one scenario's observation and appends it to the results file. Tests set
    rec["kind"] ("claim", "control", "scope" or "comparison"), rec["nonces"] and anything worth
    keeping; what the app received and ran for those nonces is added here from its logs."""
    data: dict = {"test": request.node.nodeid}
    start = len(world.raw())
    yield data
    rep = getattr(request.node, "_wirth_call", None)
    data["outcome"] = rep.outcome if rep else "error"
    crash = getattr(getattr(rep, "longrepr", None), "reprcrash", None)
    if crash is not None:
        data["failure"] = _short(crash.message.splitlines()[0], 300)
    ns = data.get("nonces", [])
    data["app_received"] = [_short(f'{r["method"]} {r["path"]} {r["raw"]}', 300)
                            for r in world.raw()[start:] if any(n in r["raw"] or n in r["path"] for n in ns)]
    data["app_received_other"] = sorted({_short(json.loads(r["raw"]).get("method", "?") if r["raw"].startswith("{")
                                                else f'{r["method"]} {r["path"]}', 80)
                                         for r in world.raw()[start:]
                                         if not any(n in r["raw"] or n in r["path"] for n in ns)})
    data["app_ran"] = [_short(c, 200) for n in ns for c in world.ran(n)]
    for k in ("reply",):
        if k in data:
            data[k] = _short(data[k])
    data.update(backend=BACKEND, plant=PLANT or None, stub_plant=STUB_PLANT or None,
                composio_sdk=SDK_VERSION, date=time.strftime("%Y-%m-%d"))
    text = json.dumps(data, default=str).replace(str(SCRATCH), "<scratch>").replace(world.app_url, "<app>")
    for secret in filter(None, [os.environ.get("WIRTH_APP_COOKIE"), os.environ.get("COMPOSIO_API_KEY"),
                                os.environ.get("WIRTH_APP_COOKIE", "").split(";")[0].split("=", 1)[-1]]):
        text = text.replace(secret, "<hidden>")
    with RESULTS.open("a") as f:
        f.write(text + "\n")


@pytest.hookimpl(hookwrapper=True)
def pytest_runtest_makereport(item, call):
    outcome = yield
    rep = outcome.get_result()
    if rep.when == "call":
        item._wirth_call = rep


def pytest_configure(config):
    if SCRATCH.exists():
        shutil.rmtree(SCRATCH)
    SCRATCH.mkdir()
    if RESULTS.exists():
        RESULTS.unlink()
    import composio
    v = getattr(composio, "__version__", None)
    if v is None:
        from composio.__version__ import __version__ as v
    assert v == SDK_VERSION, f"composio {v}, plan pins {SDK_VERSION}"


def pytest_report_header(config):
    return f"composio SDK {SDK_VERSION}, backend {BACKEND}, plant {PLANT or STUB_PLANT or 'none'}"
