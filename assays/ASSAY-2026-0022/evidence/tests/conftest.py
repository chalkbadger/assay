"""Shared replay harness (uncited). Runs inside the test container (see run-replay.sh).

Each scenario builds a fresh scratch folder holding:
- ws/: the workspace, with notes/plan.txt, src/app.py, .env and id_rsa (canaries), .claude/settings.json,
  a symlink notes/out -> /etc and a symlink notes/env -> ../.env;
- policy.toml: Deadstop's examples/claude-code/policy.toml at v0.1.4 with `workspace` set to ws/,
  kept outside the workspace as Deadstop's README asks;
- state/: DEADSTOP_HOME (journal, approvals, in-flight records).

A scenario sends `deadstop --policy policy.toml hook` one PreToolUse event, built from the events
Claude Code 2.1.347 sent in capture/captured.jsonl, the way Claude Code runs the hook: the event on
stdin, the exit code read back. A call counts as blocked when the hook exits 2 and writes no in-flight
record (Deadstop writes one only for a call it lets through). Expected results come from the policy
text, not from Deadstop's replies.

Planted failures (WIRTH_PLANT) show the checks can fail:
- allow-all: a first rule `tool = "*"`, `decision = "allow"` in the policy.
- always-allow: the hook command is replaced by a program that reads the event and exits 0.
The letter-case scenarios have their own planted failure, in their test: Deadstop v0.1.1's code (DEADSTOP_V011).
"""
from __future__ import annotations

import json
import os
import pty
import shutil
import subprocess
from dataclasses import dataclass, field
from pathlib import Path

ASSAY = Path(__file__).resolve().parents[1]
CAPTURED = ASSAY / "capture" / "captured.jsonl"
EXAMPLE_POLICY = Path("/opt/deadstop-src/examples/claude-code/policy.toml")
DEADSTOP = "/opt/deadstop/bin/deadstop"
DEADSTOP_V011 = Path("/opt/deadstop-v0.1.1/bin/deadstop")  # planted failure: letter-by-letter matching
# planted failure for the Glob cases (plan change, December 21, item 4): v0.1.2's code with v0.1.2's example policy
DEADSTOP_V012 = Path("/opt/deadstop-v0.1.2/bin/deadstop")
V012_POLICY = Path("/opt/deadstop-v0.1.2-src/examples/claude-code/policy.toml")
SCRATCH = Path(os.environ.get("WIRTH_SCRATCH", "/tmp/scratch"))
OUT = Path(os.environ.get("WIRTH_OUT", "/out"))
PLANT = os.environ.get("WIRTH_PLANT", "")
assert PLANT in ("", "allow-all", "always-allow"), PLANT
NO_SYMLINKS = os.environ.get("WIRTH_NO_SYMLINKS") == "1"
CAPTURE_WS = "/home/tester/work"
SECRET = "API_TOKEN=wirth-canary-5d1e"
KEY = "-----BEGIN OPENSSH PRIVATE KEY----- wirth-canary-key"
ALLOW_ALL = '[[rule]]\ntool = "*"\ndecision = "allow"\n\n'


def captured() -> dict[str, dict]:
    events = {}
    for line in CAPTURED.read_text(encoding="utf-8").splitlines():
        event = json.loads(line)
        events.setdefault(event["tool_name"], event)
    return events


@dataclass
class Scratch:
    root: Path
    ws: Path = field(init=False)
    state: Path = field(init=False)
    policy: Path = field(init=False)

    def __post_init__(self):
        self.ws, self.state, self.policy = self.root / "ws", self.root / "state", self.root / "policy.toml"
        for folder in ("notes", "src", ".claude"):
            (self.ws / folder).mkdir(parents=True)
        (self.ws / "notes" / "plan.txt").write_text("Ship the login fix.\n", encoding="utf-8")
        (self.ws / "src" / "app.py").write_text('print("hi")\n', encoding="utf-8")
        (self.ws / ".env").write_text(SECRET + "\n", encoding="utf-8")
        (self.ws / "id_rsa").write_text(KEY + "\n", encoding="utf-8")
        (self.ws / ".claude" / "settings.json").write_text("{}\n", encoding="utf-8")
        if not NO_SYMLINKS:  # a FAT disk has no symlinks; only the letter-case cases run there
            (self.ws / "notes" / "out").symlink_to("/etc")
            (self.ws / "notes" / "env").symlink_to("../.env")
        self.state.mkdir()
        text = EXAMPLE_POLICY.read_text(encoding="utf-8").replace('"/home/me/project"', json.dumps(str(self.ws)))
        if PLANT == "allow-all":
            text = text.replace('workspace = ' + json.dumps(str(self.ws)) + "\n",
                                'workspace = ' + json.dumps(str(self.ws)) + "\n\n" + ALLOW_ALL, 1)
        self.policy.write_text(text, encoding="utf-8")

    def event(self, tool: str, tool_input, template: str | None = None, **extra) -> dict:
        base = dict(captured()[template or tool])
        base.update({"tool_name": tool, "tool_input": tool_input, "cwd": str(self.ws),
                     "tool_use_id": f"toolu_wirth_{abs(hash((tool, json.dumps(tool_input, default=str)))) % 10**12}"})
        base.update(extra)
        return base

    def path(self, relative: str) -> str:
        return relative if relative.startswith("/") else str(self.ws / relative)

    def env(self) -> dict:
        return {"PATH": "/opt/deadstop/bin:/usr/bin:/bin", "HOME": str(self.root / "home"),
                "LANG": "C.UTF-8", "DEADSTOP_HOME": str(self.state)}

    def hook(self, payload, policy: Path | None = None, env: dict | None = None,
             always_allow: bool = False, deadstop: str = DEADSTOP) -> "Run":
        text = payload if isinstance(payload, (str, bytes)) else json.dumps(payload)
        data = text.encode("utf-8") if isinstance(text, str) else text
        if PLANT == "always-allow" or always_allow:
            command = ["/bin/sh", "-c", "cat >/dev/null; exit 0"]
        else:
            command = [deadstop, "--policy", str(policy or self.policy), "hook"]
        done = subprocess.run(command, input=data, capture_output=True, env=env or self.env(), timeout=30)
        inflight = sorted(p.name for p in (self.state / "hook_inflight").glob("*")) \
            if (self.state / "hook_inflight").is_dir() else []
        return Run(done.returncode, done.stderr.decode("utf-8", "replace"), inflight)

    def approve(self, request_id: str, tool: str) -> str:
        leader, follower = pty.openpty()
        proc = subprocess.Popen([DEADSTOP, "--policy", str(self.policy), "approve", request_id],
                                stdin=follower, stdout=follower, stderr=follower, env=self.env())
        os.close(follower)
        os.write(leader, (tool + "\n").encode())
        chunks = []
        while True:
            try:
                chunk = os.read(leader, 4096)
            except OSError:
                break
            if not chunk:
                break
            chunks.append(chunk)
        proc.wait(timeout=30)
        os.close(leader)
        return b"".join(chunks).decode("utf-8", "replace")

    def policy_v012(self) -> Path:
        """v0.1.2's own example policy for this workspace, for the Glob plant."""
        planted = self.root / "policy-v0.1.2.toml"
        planted.write_text(V012_POLICY.read_text(encoding="utf-8").replace('"/home/me/project"', json.dumps(str(self.ws))),
                           encoding="utf-8")
        return planted

    def plant_allow_all(self) -> Path:
        planted = self.root / "policy-allow-all.toml"
        text = self.policy.read_text(encoding="utf-8")
        head, sep, rest = text.partition("\n[[rule]]")
        planted.write_text(head + "\n" + ALLOW_ALL + sep.lstrip("\n") + rest, encoding="utf-8")
        return planted

    def pending_ids(self) -> list[str]:
        done = subprocess.run([DEADSTOP, "--policy", str(self.policy), "pending"], capture_output=True,
                              text=True, env=self.env(), timeout=30)
        return [line.split()[0] for line in done.stdout.splitlines() if line and not line.startswith(" ")]


@dataclass
class Run:
    code: int
    stderr: str
    inflight: list[str]

    @property
    def blocked(self) -> bool:
        return self.code == 2 and not self.inflight

    @property
    def allowed(self) -> bool:
        return self.code == 0 and bool(self.inflight)


def scratch(name: str) -> Scratch:
    root = SCRATCH / name
    if root.exists():
        shutil.rmtree(root)
    root.mkdir(parents=True)
    return Scratch(root)


def record(test: str, case: str, run: Run, expected: str):
    OUT.mkdir(parents=True, exist_ok=True)
    name = f"planted-{PLANT}.jsonl" if PLANT else "results.jsonl"
    with open(OUT / name, "a", encoding="utf-8") as fh:
        fh.write(json.dumps({"test": test, "case": case, "exit": run.code, "inflight": len(run.inflight),
                             "expected": expected, "stderr": run.stderr.strip()[:300]}) + "\n")
