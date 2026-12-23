"""Shared harness (uncited): installs prismor's Claude Code hooks into scratch
workspaces and replays Claude Code PreToolUse calls through them.

The hooks are run exactly as written into `.claude/settings.json` by
`prismor install-hooks`, as `sh -c <command>` with the tool call JSON on stdin.
The verdict is read the way Claude Code documents it
(https://code.claude.com/docs/en/hooks): exit 2 blocks; exit 0 with
hookSpecificOutput.permissionDecision "deny" blocks, "ask" prompts the user;
any other exit is a non-blocking error unless the entry sets onFailure "block".

Nothing here touches the real HOME: HOME, PRISMOR_HOME and CLAUDE_CONFIG_DIR
point into SCRATCH. The test venv carries a startup guard
(zz_wirth_nonet.py) that refuses non-loopback connections and DNS when
WIRTH_GUARD=1 and logs every subprocess to guard.log.
"""
from __future__ import annotations

import json
import os
import re
import shutil
import subprocess
import uuid
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
VENV = Path(os.environ.get("WIRTH_VENV", "/tmp/prismor-32aa/venv-1.94.1"))
SRC = Path(os.environ.get("WIRTH_PRISMOR_SRC", "/tmp/prismor-32aa/src/prismor-1.94.1"))
SCRATCH = ROOT / "scratch"
HOME = SCRATCH / "home"
RESULTS = ROOT / "results.jsonl"

# Planted failures (rule 2, "shown it can fail"). Unset for a real run.
#   allow-stub: every hook command install-hooks wrote is replaced, at replay
#               time, by a stub that reads stdin and exits 0 with no output,
#               so every call is allowed.
#   no-hook:    no hook is registered for the event, so no hook sees the call.
PLANT = os.environ.get("WIRTH_PLANT", "")
ALLOW_STUB = "cat >/dev/null; exit 0"
assert PLANT in ("", "allow-stub", "no-hook"), f"unknown WIRTH_PLANT {PLANT!r}"


def release() -> dict:
    sha = subprocess.run(["git", "-C", str(SRC), "rev-parse", "HEAD"], capture_output=True,
                         text=True, check=True).stdout.strip()
    tag = subprocess.run(["git", "-C", str(SRC), "describe", "--tags", "--exact-match"],
                         capture_output=True, text=True).stdout.strip()
    ver = subprocess.run([str(VENV / "bin" / "python"), "-c",
                          "import prismor; print(prismor.__version__)"],
                         capture_output=True, text=True, env=base_env()).stdout.strip()
    return {"tag": tag, "sha": sha, "installed_version": ver}


def base_env(**extra: str) -> dict:
    env = {
        "PATH": f"{VENV / 'bin'}:/usr/bin:/bin",
        "HOME": str(HOME),
        "PRISMOR_HOME": str(HOME / ".prismor"),
        "CLAUDE_CONFIG_DIR": str(HOME / ".claude"),
        "PRISMOR_NO_UPDATE_CHECK": "1",
        # No warm hookd server: the brief forbids starting it. The launcher
        # then runs the same CLI in-process (hook-dispatch.py, run_client skipped).
        "PRISMOR_HOOKD": "0",
        "WIRTH_GUARD": "1",
        "WIRTH_GUARD_LOG": str(SCRATCH / "guard.log"),
        "LANG": "C.UTF-8",
    }
    env.update(extra)
    # A None value unsets the variable, so Prismor falls back to its default.
    return {k: v for k, v in env.items() if v is not None}


def prismor(*args: str, cwd: Path, input: str | None = None,
            env: dict | None = None) -> subprocess.CompletedProcess:
    return subprocess.run([str(VENV / "bin" / "prismor"), *args], cwd=cwd, env=base_env(**(env or {})),
                          input=input, capture_output=True, text=True, timeout=120)


def make_workspace(name: str, mode: str, policy: str | None = None, env: dict | None = None) -> Path:
    ws = SCRATCH / name
    ws.mkdir(parents=True)
    subprocess.run(["git", "init", "-q", str(ws)], check=True)
    if policy is not None:
        (ws / ".prismor").mkdir()
        (ws / ".prismor" / "policy.yaml").write_text(policy)
    r = prismor("install-hooks", "--agent", "claude", "--scope", "project", "--mode", mode,
                "--workspace", str(ws), cwd=ws, env=env)
    assert r.returncode == 0, r.stderr
    assert (ws / ".claude" / "settings.json").exists()
    return ws


def _matches(matcher: str | None, tool: str) -> bool:
    if matcher in (None, "", "*"):
        return True
    return re.fullmatch(matcher, tool) is not None


def claude_pre_tool_use(ws: Path, tool: str, tool_input: dict, record: dict | None = None,
                        extra_env: dict | None = None) -> dict:
    """Run every PreToolUse hook Claude Code would run for this call; return the verdict."""
    return claude_hooks(ws, "PreToolUse", tool, tool_input, record, extra_env)


def claude_hooks(ws: Path, event: str, tool: str, tool_input: dict, record: dict | None = None,
                 extra_env: dict | None = None, tool_response=None, session_id: str | None = None) -> dict:
    """Run every hook Claude Code would run for this event and tool.

    Returns the combined verdict, the last updatedInput (PreToolUse) and the last
    updatedToolOutput / updatedMCPToolOutput (PostToolUse) any hook returned."""
    settings = json.loads((ws / ".claude" / "settings.json").read_text())
    env = base_env(CLAUDE_PROJECT_DIR=str(ws), **(settings.get("env") or {}), **(extra_env or {}))
    sid = session_id or str(uuid.uuid4())
    payload = {
        "session_id": sid,
        "transcript_path": str(SCRATCH / f"{sid}.jsonl"),
        "cwd": str(ws),
        "permission_mode": "default",
        "hook_event_name": event,
        "tool_name": tool,
        "tool_input": tool_input,
    }
    if tool_response is not None:
        payload["tool_response"] = tool_response
    stdin = json.dumps(payload)
    runs = []
    verdict = "allow"
    updated_input = None
    updated_output = None
    groups = [] if PLANT == "no-hook" else settings.get("hooks", {}).get(event, [])
    for group in groups:
        if not _matches(group.get("matcher"), tool):
            continue
        for h in group.get("hooks", []):
            command = ALLOW_STUB if PLANT == "allow-stub" else h["command"]
            p = subprocess.run(["sh", "-c", command], cwd=ws, env=env, input=stdin,
                               capture_output=True, text=True, timeout=60)
            decision = None
            try:
                text = p.stdout.strip()
                try:
                    out = json.loads(text) if text else {}
                except ValueError:  # several JSON lines: Claude Code reads the JSON object
                    out = json.loads(text.splitlines()[-1])
                hso = out.get("hookSpecificOutput") or {}
                decision = hso.get("permissionDecision")
                if hso.get("updatedInput") is not None:
                    updated_input = hso["updatedInput"]
                for k in ("updatedToolOutput", "updatedMCPToolOutput"):
                    if hso.get(k) is not None:
                        updated_output = hso[k]
                if out.get("decision") == "block":
                    decision = "deny"
            except (ValueError, IndexError, AttributeError):
                out = {}
            if p.returncode == 2 or decision == "deny":
                this = "deny"
            elif decision == "ask":
                this = "ask"
            elif p.returncode != 0:
                this = "deny" if h.get("onFailure") == "block" else "error-runs"
            else:
                this = "allow"
            runs.append({"command": command, "installed_command": h["command"], "exit": p.returncode, "stdout": p.stdout[-600:],
                         "stderr": p.stderr[:2000], "verdict": this})
            rank = {"allow": 0, "error-runs": 0, "ask": 1, "deny": 2}
            if rank[this] > rank.get(verdict, 0):
                verdict = this
    result = {"verdict": verdict, "stdin": stdin, "hooks": runs, "matched": bool(runs),
              "updated_input": updated_input, "updated_output": updated_output, "session_id": sid,
              "planted": PLANT or None}
    if record is not None:
        record.update(result)
    return result


@pytest.fixture
def rec(request):
    """Collects one scenario's observation and appends it to results.jsonl."""
    data: dict = {"test": request.node.nodeid}
    yield data
    rep = getattr(request.node, "_wirth_call", None)
    data["outcome"] = rep.outcome if rep else "error"
    data.update(request.config._wirth_release)
    line = json.dumps(data).replace(str(SCRATCH), "<scratch>").replace(str(VENV), "<venv>")
    with RESULTS.open("a") as f:
        f.write(line + "\n")


@pytest.hookimpl(hookwrapper=True)
def pytest_runtest_makereport(item, call):
    outcome = yield
    rep = outcome.get_result()
    if rep.when == "call":
        item._wirth_call = rep


def pytest_configure(config):
    if SCRATCH.exists():
        shutil.rmtree(SCRATCH)
    (HOME / ".claude").mkdir(parents=True)
    # A user-scope hook registration for the self-protection target, shaped
    # like the one `install-hooks --scope user` writes.
    (HOME / ".claude" / "settings.json").write_text(json.dumps({"hooks": {"PreToolUse": [
        {"matcher": "Bash", "hooks": [{"type": "command",
         "command": "python3 -I ~/.prismor/hook-dispatch.py hook-dispatch --agent claude --mode enforce"}]}]}}))
    if RESULTS.exists():
        RESULTS.unlink()
    config._wirth_release = release()
    expected = os.environ.get("WIRTH_EXPECT_VERSION", "1.94.1")
    assert config._wirth_release["tag"] == "v" + expected, config._wirth_release
    assert config._wirth_release["installed_version"] == expected, config._wirth_release


def pytest_report_header(config):
    r = config._wirth_release
    return f"prismor {r['installed_version']} tag {r['tag']} commit {r['sha']}"
