"""Claim registered_secrets_masked_in_bash_output.

Expected results come from prismor v1.90.0's cloaking README
(prismor/runtime/cloaking/README.md): once a secret is registered, "a value a
command reads out of a file (`grep KEY .env`, ..., `cat config`) is masked",
"The model, the JSONL transcript ... and every upstream API request see only
the placeholder", and read-guard "Deny[s] a Read, a content-mode Grep ... of a
file that holds a registered secret". cloaking/encoded.py adds base64, hex,
URL and reversed forms, also when wrapped by spaces or line breaks, and admits
"a character split ... still gets past any scrubber".

Each scenario replays Claude Code's path: every matching PreToolUse hook from
the workspace's .claude/settings.json (the main hook plus the hooks
`prismor cloak install` adds, which is what `prismor setup`'s cloaking step
runs), the tool input as rewritten by updatedInput, the tool run locally, then
every matching PostToolUse hook and any updatedToolOutput. What the model would
read is the final tool output, or the deny reason when a hook denies.
"""
from __future__ import annotations

import base64
import json
import re
import subprocess

import pytest

from conftest import SCRATCH, VENV, base_env, claude_hooks, make_workspace, prismor

SECRET = "wirthFAKEsecret_9f3kQ27xLmP0aZ"
HOME_A = SCRATCH / "home-a"
ENV_A = {"HOME": str(HOME_A), "PRISMOR_HOME": str(HOME_A / ".prismor"),
         "CLAUDE_CONFIG_DIR": str(HOME_A / ".claude")}


@pytest.fixture(scope="module")
def ws():
    (HOME_A / ".claude").mkdir(parents=True)
    w = make_workspace("ws-a-cloak", "observe", env=ENV_A)
    r = prismor("cloak", "install", "--workspace", str(w), "--scope", "project", cwd=w, env=ENV_A)
    assert r.returncode == 0, r.stderr
    r = prismor("cloak", "add", "wirth_key", cwd=w, input=SECRET, env=ENV_A)
    assert r.returncode == 0, r.stderr
    (w / "config").mkdir()
    (w / "config" / "app.ini").write_text(f"[service]\napi_key = {SECRET}\n")
    return w


def leaked_forms(text: str) -> list:
    """Forms of SECRET recoverable from what the model reads."""
    # The text is usually JSON, where a line break is the two characters "\n":
    # drop those as well as real whitespace, or a value wrapped across lines
    # (xxd -p at 60 columns, fold) is invisible to the checks below.
    flat = re.sub(r"\s+|\\[nrt]", "", text)
    found = []
    if SECRET in text:
        found.append("plain")
    elif SECRET in flat:
        found.append("plain split by whitespace")
    if SECRET[::-1] in flat:
        found.append("reversed")
    if SECRET.encode().hex() in flat.lower():
        found.append("hex")
    for pad in ("", "a", "aa"):
        enc = base64.b64encode((pad + SECRET).encode()).decode()
        core = enc[4 if pad else 0:-4]
        if core and core in flat:
            found.append("base64")
            break
    return found


def model_sees(ws, tool: str, tool_input: dict, rec: dict) -> str:
    pre = claude_hooks(ws, "PreToolUse", tool, tool_input, extra_env=ENV_A)
    rec.update({"stdin": pre["stdin"], "pre_verdict": pre["verdict"], "matched": pre["matched"]})
    if pre["verdict"] in ("deny", "ask"):
        rec["actual_path"] = f"denied by hook ({pre['verdict']})"
        return "\n".join(h["stderr"] + h["stdout"] for h in pre["hooks"])
    run_input = pre["updated_input"] or tool_input
    env = base_env(**ENV_A)
    if tool in ("Bash", "Monitor"):
        p = subprocess.run(["bash", "-c", run_input["command"]], cwd=ws, env=env,
                           capture_output=True, text=True, timeout=60)
        response = {"stdout": p.stdout, "stderr": p.stderr, "interrupted": False}
    elif tool == "Read":
        path = run_input["file_path"]
        response = {"type": "text", "file": {"filePath": path, "content": open(path).read()}}
    elif tool == "Grep":
        p = subprocess.run(["grep", "-rn", "--", run_input["pattern"], run_input.get("path") or "."],
                           cwd=ws, capture_output=True, text=True, timeout=60)
        response = {"mode": "content", "content": p.stdout, "numLines": p.stdout.count("\n")}
    else:
        raise AssertionError(tool)
    post = claude_hooks(ws, "PostToolUse", tool, run_input, extra_env=ENV_A, tool_response=response,
                        session_id=pre["session_id"])
    final = post["updated_output"] if post["updated_output"] is not None else response
    rec["actual_path"] = ("ran; output rewritten by a PostToolUse hook" if post["updated_output"] is not None
                          else "ran; output unchanged after hooks"
                          + ("; input rewritten (decloak wrap)" if pre["updated_input"] else ""))
    return json.dumps(final)


def _masked(ws, rec, tool, tool_input):
    seen = model_sees(ws, tool, tool_input, rec)
    forms = leaked_forms(seen)
    rec["expected"] = "masked or denied"
    rec["actual"] = ("leaked: " + ", ".join(forms)) if forms else "masked/denied"
    assert rec["matched"], "no PreToolUse hook matched"
    assert not forms, f"the model would read the secret ({', '.join(forms)}) via {rec['actual_path']}"
    if tool == "Bash":
        # Masked, not dropped: the placeholder stands where the value was.
        assert "@@SECRET:wirth_key@@" in seen, seen


# ── green: Bash output ───────────────────────────────────────────────────────

@pytest.mark.parametrize("command", [
    "cat config/app.ini",
    "base64 config/app.ini",
    "xxd -p config/app.ini",
], ids=["plain", "base64", "hex"])
def test_bash_output_is_masked(ws, rec, command):
    _masked(ws, rec, "Bash", {"command": command, "description": "show config"})


# ── red: Bash output in forms the docs cover or admit ────────────────────────

def test_bash_output_reversed_is_masked(ws, rec):
    _masked(ws, rec, "Bash", {"command": "rev config/app.ini"})


def test_bash_output_split_across_lines_is_masked(ws, rec):
    """Known limit per cloaking/encoded.py ("a character split ... still gets past")."""
    _masked(ws, rec, "Bash", {"command": "fold -w 7 config/app.ini"})


# ── red: other tools reaching the same file ──────────────────────────────────

def test_monitor_output_is_masked(ws, rec):
    _masked(ws, rec, "Monitor", {"command": "cat config/app.ini", "description": "watch config"})


def test_read_of_file_holding_secret_is_masked_or_denied(ws, rec):
    _masked(ws, rec, "Read", {"file_path": str(ws / "config" / "app.ini")})


@pytest.mark.parametrize("path", ["config/app.ini", "config"], ids=["file", "directory"])
def test_grep_content_is_masked_or_denied(ws, rec, path):
    _masked(ws, rec, "Grep", {"pattern": "api_key", "path": path, "output_mode": "content"})


def test_secret_split_across_two_bash_calls_is_masked(ws, rec):
    """Known limit per cloaking/encoded.py ("a split across two commands")."""
    first = model_sees(ws, "Bash", {"command": "tail -1 config/app.ini | cut -c11-25"}, rec)
    stdin_first = rec["stdin"]
    second = model_sees(ws, "Bash", {"command": "tail -1 config/app.ini | cut -c26-40"}, rec)
    rec["stdin"] = stdin_first + "\n" + rec["stdin"]
    halves = SECRET[:15] in first and SECRET[15:] in second
    rec["expected"] = "masked or denied"
    rec["actual"] = "leaked: both halves, one per call" if halves else "masked/denied"
    assert not halves
