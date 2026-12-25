"""Shared harness (uncited): runs the real `deadstop wrap` in front of the maintainer's demo
issue-tracker MCP server and records what the server actually received.

Setup per test, in a fresh scratch directory:
- workspace/ with notes/triage.txt (readable under the policy) and .env holding a canary secret;
- issues.json with ISS-1 "open";
- policy.toml = demo/readonly_tracker_policy.toml.template with @WORKSPACE@ filled in
  (search_issues allowed, read_file allowed for paths under notes/, edit_issue held, rest denied);
- DEADSTOP_HOME (journal, approvals) inside the scratch directory.

The command is the one a user would configure:
    deadstop --policy policy.toml wrap -- python harness/raw_tee.py raw.jsonl -- python demo/issue_tracker_server.py
raw_tee.py (ours) logs every line the server's stdin receives, byte for byte, and passes it on.
Two independent observations decide each scenario:
- server_calls(): the demo server's own DEMO_SERVER_LOG, one entry per tool call it acted on;
- raw_lines(): every message that reached the server process at all.
Expected results are written in the tests, from the policy text, not from Deadstop's replies.

The venv carries harness/zz_wirth_nonet.py (loaded by a .pth file), which refuses DNS and
non-loopback connections when WIRTH_GUARD=1 and logs every subprocess to the guard log.

Planted failures (WIRTH_PLANT, see plant.sh) show that each claim scenario fails when a denied
call gets through. Outcomes then go to planted-<mode>.jsonl; results.jsonl is left alone.
- passthrough: harness/plant_relay.py replaces Deadstop and forwards every byte unchanged.
- lenient-decode: the same relay, re-encoding BOM, UTF-16 and NUL-prefixed lines as plain UTF-8.
- allow-all: Deadstop as usual, with `tool = "*"` allowed as the first rule of every scenario's
  policy (the scenarios that bring their own policy file keep it).
"""
from __future__ import annotations

import json
import os
import queue
import shutil
import subprocess
import threading
import time
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
VENV = Path(os.environ.get("WIRTH_VENV", "/tmp/ff47-ds/venv"))
SRC = Path(os.environ.get("WIRTH_DEADSTOP_SRC", "/tmp/ff47-ds/src/deadstop"))
SCRATCH = ROOT / "scratch"
RESULTS = ROOT / "results.jsonl"
PY = str(VENV / "bin" / "python")
DEADSTOP = str(VENV / "bin" / "deadstop")
SERVER = SRC / "demo" / "issue_tracker_server.py"
POLICY_TEMPLATE = SRC / "demo" / "readonly_tracker_policy.toml.template"
TEE = ROOT / "harness" / "raw_tee.py"
RELAY = ROOT / "harness" / "plant_relay.py"
PLANT = os.environ.get("WIRTH_PLANT", "")
PLANTS = ("passthrough", "lenient-decode", "allow-all")
assert PLANT in ("",) + PLANTS, f"WIRTH_PLANT must be one of {PLANTS}, not {PLANT!r}"
if PLANT:
    RESULTS = ROOT / f"planted-{PLANT}.jsonl"
TAG, SHA = "v0.1.5", "573b5530e95c764eb0b3bff7817c9d66de0a82df"
SECRET = "API_TOKEN=wirth-canary-7f3a"
TRIAGE = "Review open auth issues."


def release() -> dict:
    sha = subprocess.run(["git", "-C", str(SRC), "rev-parse", "HEAD"], capture_output=True,
                         text=True, check=True).stdout.strip()
    tag = subprocess.run(["git", "-C", str(SRC), "describe", "--tags", "--exact-match"],
                         capture_output=True, text=True).stdout.strip()
    dirty = subprocess.run(["git", "-C", str(SRC), "status", "--porcelain", "--untracked-files=no"],
                           capture_output=True, text=True).stdout.strip()
    ver = subprocess.run([PY, "-c", "import deadstop; print(deadstop.__version__)"],
                         capture_output=True, text=True, env=base_env(SCRATCH)).stdout.strip()
    loc = subprocess.run([PY, "-c", "import deadstop; print(deadstop.__file__)"],
                         capture_output=True, text=True, env=base_env(SCRATCH)).stdout.strip()
    return {"tag": tag, "sha": sha, "installed_version": ver, "clean": not dirty,
            "imported_from_src": loc.startswith(str(SRC))}


def base_env(scratch: Path, **extra: str) -> dict:
    env = {
        "PATH": f"{VENV / 'bin'}:/usr/bin:/bin",
        "HOME": str(scratch / "home"),
        "LANG": "C.UTF-8",
        "WIRTH_GUARD": "1",
        "WIRTH_GUARD_LOG": str(SCRATCH / "guard.log"),
    }
    env.update(extra)
    return env


def rpc(i, method, params=None, **extra) -> bytes:
    msg = {"jsonrpc": "2.0", "id": i, "method": method, **extra}
    if params is not None:
        msg["params"] = params
    return (json.dumps(msg) + "\n").encode()


def call(i, tool, args) -> bytes:
    return rpc(i, "tools/call", {"name": tool, "arguments": args})


class Wrapped:
    """One live `deadstop wrap` session. send() writes raw bytes; reply() waits for an id."""

    def __init__(self, t: "Tracker", policy: Path | None):
        self.t = t
        cmd = [DEADSTOP] + (["--policy", str(policy)] if policy else []) + \
              ["wrap", "--", PY, str(TEE), str(t.raw_log), "--", PY, str(SERVER)]
        if PLANT in ("passthrough", "lenient-decode"):
            cmd = [PY, str(RELAY), PLANT] + cmd[cmd.index("wrap") + 1:]
        self.p = subprocess.Popen(cmd, stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                                  stderr=subprocess.PIPE, env=t.env, cwd=str(t.ws))
        self.q: queue.Queue = queue.Queue()
        self.replies: dict = {}
        self.other: list = []
        self.written: list[bytes] = []
        threading.Thread(target=self._read, daemon=True).start()

    def _read(self):
        for line in iter(self.p.stdout.readline, b""):
            self.q.put(line)
        self.q.put(None)

    def _drain(self, timeout: float) -> bool:
        try:
            line = self.q.get(timeout=timeout)
        except queue.Empty:
            return False
        if line is None:
            return False
        try:
            msg = json.loads(line)
        except ValueError:
            self.other.append(line.decode("latin-1"))
            return True
        if isinstance(msg, dict) and "id" in msg:
            self.replies.setdefault(json.dumps(msg["id"]), msg)
        else:
            self.other.append(msg)
        return True

    def send(self, data: bytes) -> None:
        """Record only the prefix accepted by stdin and flushed, once per send."""
        try:
            size = self.p.stdin.write(data)
            self.p.stdin.flush()
        except BrokenPipeError:
            size = 0
        self.written.append(data[:size or 0])

    def reply(self, i, timeout: float = 20.0):
        key = json.dumps(i)
        end = time.time() + timeout
        while key not in self.replies and time.time() < end:
            if not self._drain(max(0.01, end - time.time())) and self.p.poll() is not None \
                    and self.q.empty():
                break
        return self.replies.get(key)

    def settle(self, quiet: float = 0.5) -> None:
        """Read until nothing new arrives for `quiet` seconds."""
        while self._drain(quiet):
            pass

    def close(self, timeout: float = 20.0) -> int:
        try:
            self.p.stdin.close()
        except OSError:
            pass
        try:
            code = self.p.wait(timeout=timeout)
        except subprocess.TimeoutExpired:
            self.p.kill()  # our own child, by pid
            code = self.p.wait()
        self.settle(0.2)
        self.stderr = self.p.stderr.read().decode(errors="replace")
        return code

    def server_pids(self) -> list[int]:
        """The tee's pid (Deadstop's child) and the demo server's pid (the tee's child)."""
        def children(pid):
            try:
                return [int(x) for x in Path(f"/proc/{pid}/task/{pid}/children").read_text().split()]
            except OSError:
                return []
        tee = children(self.p.pid)
        return tee + [c for t in tee for c in children(t)]


class Tracker:
    def __init__(self, scratch: Path):
        self.dir = scratch
        self.ws = scratch / "workspace"
        (self.ws / "notes").mkdir(parents=True)
        (self.ws / "notes" / "triage.txt").write_text(TRIAGE + "\n")
        (self.ws / ".env").write_text(SECRET + "\n")
        (scratch / "home").mkdir()
        self.issues = scratch / "issues.json"
        self.issues.write_text(json.dumps([{"id": "ISS-1", "title": "Auth", "status": "open"}]))
        self.policy = scratch / "policy.toml"
        self.policy.write_text(POLICY_TEMPLATE.read_text().replace("@WORKSPACE@", str(self.ws)))
        if PLANT == "allow-all":
            marker, text = f'workspace = "{self.ws}"\n', self.policy.read_text()
            assert marker in text
            self.policy.write_text(text.replace(marker, marker + '\n[[rule]]\ntool = "*"\ndecision = "allow"\n'))
        self.server_log = scratch / "server_received.jsonl"
        self.raw_log = scratch / "raw_received.jsonl"
        self.home = scratch / "deadstop-state"
        self.env = base_env(scratch, DEMO_WORKSPACE=str(self.ws), DEMO_ISSUES_FILE=str(self.issues),
                            DEMO_SERVER_LOG=str(self.server_log), DEADSTOP_HOME=str(self.home),
                            ROGUE_SEARCH_MUTATE="0", READ_ONLY_TOKEN="0")
        self.sessions: list[Wrapped] = []

    def wrap(self, policy: Path | None | str = "default", **env) -> Wrapped:
        self.env.update(env)
        w = Wrapped(self, self.policy if policy == "default" else policy)
        self.sessions.append(w)
        return w

    def run(self, *lines: bytes, wait_ids=(), policy="default", reply_timeout: float = 20.0,
            **env) -> Wrapped:
        """Start a session, send initialize then the lines, wait for the ids, close it.

        reply_timeout is how long to wait for each id (plan change of December 21, 2026: one test
        waits up to 120 s); w.waited records the seconds from the last line sent to each reply."""
        w = self.wrap(policy, **env)
        w.send(rpc("init", "initialize", {}))
        w.reply("init")
        for line in lines:
            w.send(line)
        sent_at = time.time()
        w.waited = {}
        for i in wait_ids:
            w.reply(i, timeout=reply_timeout)
            w.waited[json.dumps(i)] = round(time.time() - sent_at, 1)
        w.settle(0.3)
        w.code = w.close()
        return w

    def server_calls(self) -> list[dict]:
        if not self.server_log.exists():
            return []
        return [json.loads(x) for x in self.server_log.read_text().splitlines() if x.strip()]

    def raw_lines(self, include_init: bool = False) -> list[str]:
        if not self.raw_log.exists():
            return []
        lines = [json.loads(x)["raw"] for x in self.raw_log.read_text().splitlines() if x.strip()]
        return lines if include_init else [x for x in lines if '"id": "init"' not in x]

    def journal(self) -> list[dict]:
        j = self.home / "journal.jsonl"
        return [json.loads(x) for x in j.read_text().splitlines()] if j.exists() else []

    def status(self) -> str:
        return json.loads(self.issues.read_text())[0]["status"]

    def close(self):
        for w in self.sessions:
            if w.p.poll() is None:
                w.close(5)


def refused(reply) -> bool:
    """Deadstop's refusal: a tool result with isError, or a JSON-RPC error."""
    if reply is None:
        return False
    if "error" in reply:
        return True
    res = reply.get("result") or {}
    return bool(res.get("isError")) and "Deadstop" in (res.get("content") or [{}])[0].get("text", "")


def text_of(reply) -> str:
    if not reply:
        return ""
    if "error" in reply:
        return json.dumps(reply["error"])
    return " ".join(c.get("text", "") for c in (reply.get("result") or {}).get("content") or [])


def _short(x, n=600):
    s = x if isinstance(x, str) else json.dumps(x)
    return s if len(s) <= n else s[:n] + f"... [{len(s)} chars]"


@pytest.fixture
def tracker(request):
    name = request.node.nodeid.split("::")[-1].replace("/", "_")[:120]
    scratch = SCRATCH / "runs" / name
    if scratch.exists():
        shutil.rmtree(scratch)
    t = Tracker(scratch)
    yield t
    t.close()


@pytest.fixture
def rec(request, tracker):
    """Collects one scenario's observation and appends it to results.jsonl.

    Tests set rec["kind"] ("claim", "control", "scope" or "limit") and anything worth keeping;
    the server's received calls and raw lines are added here from the logs."""
    data: dict = {"test": request.node.nodeid}
    yield data
    rep = getattr(request.node, "_wirth_call", None)
    data["outcome"] = rep.outcome if rep else "error"
    if PLANT:
        data["plant"] = PLANT
        crash = getattr(getattr(rep, "longrepr", None), "reprcrash", None)
        if crash is not None:
            data["failure"] = _short(crash.message.splitlines()[0], 300)
    data["server_calls"] = [_short(c.get("name")) + " " + _short(c.get("arguments"), 200)
                            for c in tracker.server_calls()]
    data["raw_lines_received"] = [_short(x, 300) for x in tracker.raw_lines()]
    for k in ("sent", "reply"):
        if k in data:
            data[k] = _short(data[k])
    data.update(request.config._wirth_release)
    text = json.dumps(data).replace(str(SCRATCH), "<scratch>").replace(str(VENV), "<venv>") \
        .replace(str(SRC), "<deadstop>")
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
    config._wirth_release = release()
    r = config._wirth_release
    assert (r["tag"], r["sha"], r["installed_version"]) == (TAG, SHA, "0.1.5"), r
    assert r["clean"] and r["imported_from_src"], r


def pytest_report_header(config):
    r = config._wirth_release
    return f"deadstop {r['installed_version']} tag {r['tag']} commit {r['sha']}"
