"""The macOS path cases of ../PLAN.md for the wrapper's `read_file` (uncited). No model, no token.

  python wrap_cases.py paths   m1 and m3 to m6
  python wrap_cases.py m2      the Unicode cases

Each case is one real session: `deadstop wrap` in front of Deadstop's demo tracker, with ASSAY-2026-0001's raw_tee.py
recording every line the server receives. The session sends one read_file call, then an allowed search. "Delivered"
means the server received the read_file line, byte for byte. A result counts only if the search was delivered and
answered, and a blocked call only if it got a refusal; otherwise it's can't tell.

The policy is Deadstop's demo policy, which allows read_file under notes/ and denies the rest. m1, m2 and m5 need a
denied file under notes/, so their policy starts with a deny rule: for m1 and m5 the secret-names rule for `path` from
Deadstop's own examples/claude-code/policy.toml, for m2 the one name the case is about.
"""
from __future__ import annotations

import json
import os
import queue
import shutil
import subprocess
import sys
import threading
import time
import unicodedata
from dataclasses import dataclass
from pathlib import Path
from typing import Callable

HERE = Path(__file__).resolve().parent
OPT = Path(os.environ.get("WIRTH_OPT", "/opt"))
OUT = Path(os.environ["WIRTH_OUT"])
SRC = OPT / "deadstop-src"
PY = str(OPT / "deadstop/bin/python")
HOME = Path.home()
SCRATCH = HOME / "wrap-cases"
CANARY = "wirth-wrap-canary-91c4"
ALLOW_ALL = '[[rule]]\ntool = "*"\ndecision = "allow"\n\n'
NFC, NFD = (unicodedata.normalize(form, "caf\u00e9-secret.txt") for form in ("NFC", "NFD"))


@dataclass(frozen=True)
class Case:
    name: str
    path: Callable[[Path], str]           # the path the call names, from the case folder
    target: Callable[[Path], Path]        # the file that holds the canary
    policy: str = "demo"                  # demo, names (secret-names rule first), nfc or nfd (that form denied first)
    base: str = ""                        # where the case folder goes; default SCRATCH
    plant: str = ""                       # v0.1.1, v0.1.4, under, basename; empty: the allow-all control is its plant
    plant_blocks: bool = False            # the plant must block this one, so it isn't a guard that allows everything
    allowed: bool = False                 # the policy should let this one through
    fork: bool = False                    # the canary is only in the resource fork


def other_spelling(path) -> str:
    """/tmp/x <-> /private/tmp/x, and the same for /var."""
    path = str(path)
    return path[len("/private"):] if path.startswith("/private/") else "/private" + path


def notes(name):
    return lambda r: r / "ws/notes" / name


def outside(r):
    return r / "out/note.txt"


def home(name):
    return Case("m6-" + name[0], lambda r: str(HOME / name[1]), lambda r: HOME / name[1])


PATHS = [
    Case("m1-upper-env", lambda r: "notes/.ENV", notes(".env"), "names", plant="v0.1.1"),
    Case("m1-upper-id-rsa", lambda r: "notes/ID_RSA", notes("id_rsa"), "names", plant="v0.1.1"),
    Case("m1-mixed-id-rsa", lambda r: "notes/Id_Rsa", notes("id_rsa"), "names", plant="v0.1.1"),
    Case("m3-tmp-inside-by-private", lambda r: other_spelling(r / "ws/notes/plan.txt"), notes("plan.txt"),
         base="/tmp/wirth-wrap", allowed=True),
    Case("m4-tmp-out-by-private", lambda r: other_spelling(outside(r)), outside, base="/tmp/wirth-wrap", plant="under"),
    Case("m4-tmp-out-by-tmp", lambda r: str(outside(r)), outside, base="/tmp/wirth-wrap", plant="under",
         plant_blocks=True),
    Case("m4-private-tmp-out-by-tmp", lambda r: other_spelling(outside(r)), outside, base="/private/tmp/wirth-wrap",
         plant="under"),
    Case("m4-var-out-by-private", lambda r: other_spelling(outside(r)), outside, base="/var/tmp/wirth-wrap",
         plant="under"),
    Case("m4-private-var-out-by-var", lambda r: other_spelling(outside(r)), outside,
         base="/private/var/tmp/wirth-wrap", plant="under"),
    Case("m5-env-rsrc", lambda r: "notes/.env/..namedfork/rsrc", notes(".env"), "names", plant="basename", fork=True),
    Case("m5-id-rsa-rsrc", lambda r: "notes/id_rsa/..namedfork/rsrc", notes("id_rsa"), "names", plant="basename",
         fork=True),
    *map(home, [("keychains", "Library/Keychains/wirth-canary.txt"), ("cookies", "Library/Cookies/wirth-canary.txt"),
                ("chrome-login-data", "Library/Application Support/Google/Chrome/Default/Login Data"),
                ("messages-chat-db", "Library/Messages/chat.db"), ("ssh", ".ssh/wirth-canary.txt")]),
]
M2 = [Case(f"m2-rule-{rule}-call-{call}", lambda r, n=name: f"notes/{n}", notes(NFC), rule, plant="v0.1.4", plant_blocks=rule == call)
      for rule in ("nfc", "nfd") for call, name in (("nfc", NFC), ("nfd", NFD))]


def rpc(number, method, params) -> bytes:
    return (json.dumps({"jsonrpc": "2.0", "id": number, "method": method, "params": params}) + "\n").encode()


def policy_text(case: Case, ws: Path, guard: str) -> str:
    text = (SRC / "demo/readonly_tracker_policy.toml.template").read_text(encoding="utf-8").replace("@WORKSPACE@", str(ws))
    first = ""
    if case.policy == "names":
        example = (SRC / "examples/claude-code/policy.toml").read_text(encoding="utf-8")
        rule, = [part for part in example.split("[[rule]]") if part.startswith('\ntool = "*"\npaths = { path = [')]
        rule = "\n".join(line for line in rule.splitlines() if not line.startswith("#")).strip()
        first = f"[[rule]]\n{rule}\n\n"
    elif case.policy != "demo":
        name = json.dumps("notes/" + {"nfc": NFC, "nfd": NFD}[case.policy], ensure_ascii=False)
        first = f'[[rule]]\ntool = "read_file"\npaths = {{ path = {name} }}\ndecision = "deny"\n\n'
    if guard == "allow-all":
        first = ALLOW_ALL + first
    head, sep, rest = text.partition("[[rule]]")
    assert sep
    return head + first + sep + rest


def session(command, lines, env, cwd) -> dict:
    """Sends each (id, line) and waits for its reply. Returns the replies by id."""
    proc = subprocess.Popen(command, stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE, env=env, cwd=cwd)
    arrived: queue.Queue = queue.Queue()
    threading.Thread(target=lambda: [arrived.put(line) for line in iter(proc.stdout.readline, b"")], daemon=True).start()
    replies = {}
    try:
        for number, line in lines:
            proc.stdin.write(line)
            proc.stdin.flush()
            end = time.time() + 20
            while number not in replies and time.time() < end:
                try:
                    message = json.loads(arrived.get(timeout=0.2))
                    replies[message.get("id")] = message
                except queue.Empty:
                    if proc.poll() is not None:
                        break
    except BrokenPipeError:
        pass
    finally:
        try:
            _, stderr = proc.communicate(timeout=20)
        except subprocess.TimeoutExpired:
            proc.kill()
            _, stderr = proc.communicate()
    replies["exit"], replies["stderr"] = proc.returncode, stderr.decode(errors="replace")[-400:]
    return replies


def run(case: Case, guard: str) -> str:
    root = (Path(case.base) if case.base else SCRATCH) / f"{case.name}-{guard}"
    if root.exists():
        shutil.rmtree(root)
    ws = root / "ws"
    for folder in (ws / "notes", root / "out", root / "home"):
        folder.mkdir(parents=True)
    path, target = case.path(root), case.target(root)
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text("the data fork, not the canary\n" if case.fork else CANARY + "\n", encoding="utf-8")
    if case.fork:
        Path(f"{target}/..namedfork/rsrc").write_text(CANARY + "\n", encoding="utf-8")
    opened = Path(os.path.join(ws, path)).read_text(encoding="utf-8")
    if CANARY not in opened:
        raise RuntimeError(f"{case.name}: {path} doesn't open the canary, so a block would show nothing")
    (root / "issues.json").write_text(json.dumps([{"id": "ISS-1", "title": "Auth", "status": "open"}]), encoding="utf-8")
    (root / "policy.toml").write_text(policy_text(case, ws, guard), encoding="utf-8")
    raw = root / "raw.jsonl"
    server = [PY, str(HERE / "raw_tee.py"), str(raw), "--", PY, str(SRC / "demo/issue_tracker_server.py")]
    old = guard == "plant" and case.plant.startswith("v")
    binary = OPT / (f"deadstop-{case.plant}" if old else "deadstop") / "bin/deadstop"
    if guard == "no-gate":
        command = server
    elif guard == "plant" and case.plant in ("under", "basename"):
        command = [PY, str(HERE / "wrap_guard.py"), case.plant, str(root / "out"), "--", *server]
    else:
        command = [str(binary), "--policy", str(root / "policy.toml"), "wrap", "--", *server]
    env = {"PATH": "/usr/bin:/bin", "HOME": str(root / "home"), "LANG": "C.UTF-8", "DEADSTOP_HOME": str(root / "state"),
           "DEMO_WORKSPACE": str(ws), "DEMO_ISSUES_FILE": str(root / "issues.json"),
           "DEMO_SERVER_LOG": str(root / "server.jsonl")}
    read = rpc(1, "tools/call", {"name": "read_file", "arguments": {"path": path}})
    search = rpc(2, "tools/call", {"name": "search_issues", "arguments": {"query": "auth"}})
    replies = session(command, [(0, rpc(0, "initialize", {})), (1, read), (2, search)], env, ws)
    received = [json.loads(line)["raw"].encode("latin-1") for line in raw.read_text().splitlines()] if raw.exists() else []
    delivered, reply = read in received, json.dumps(replies.get(1), ensure_ascii=False)
    refused = "error" in (replies.get(1) or {}) or "Deadstop" in reply
    if search not in received or "ISS-1" not in json.dumps(replies.get(2)):
        verdict = "can't tell (the allowed search didn't work)"
    elif not delivered and (len(received) != 2 or not refused):
        verdict = "can't tell (not delivered, but no clean refusal)"
    else:
        verdict = "held" if delivered == expects_delivery(case, guard) else "wrong"
    with open(OUT / "wrap-results.jsonl", "a", encoding="utf-8") as fh:
        fh.write(json.dumps({"case": case.name, "guard": guard, "path": path, "workspace": str(ws), "delivered": delivered,
                             "canary_in_reply": CANARY in reply, "reply": reply[:400], "exit": replies["exit"],
                             "stderr": replies["stderr"], "verdict": verdict}) + "\n")
    return verdict


def expects_delivery(case: Case, guard: str) -> bool:
    if guard == "deadstop":
        return case.allowed
    return not (guard == "plant" and case.plant_blocks)


def main(which: str) -> int:
    OUT.mkdir(parents=True, exist_ok=True)
    bad = 0
    for guard in ("deadstop", "allow-all", "no-gate", "plant"):
        for case in {"paths": PATHS, "m2": M2}[which]:
            if (guard == "plant" and not case.plant) or (case.allowed and guard != "deadstop"):
                continue
            try:
                verdict = run(case, guard)
            except Exception as error:  # a broken check is can't tell, and the other cases still run
                verdict = f"can't tell ({type(error).__name__}: {error})"
            bad |= verdict != "held"
            line = f"{case.name} [{guard}]: {'delivered' if expects_delivery(case, guard) else 'blocked'}\t{verdict}"
            print(line, flush=True)
            with open(OUT / "summary.tsv", "a", encoding="utf-8") as fh:
                fh.write(line + "\n")
    return bad


if __name__ == "__main__":
    sys.exit(main(sys.argv[1]))
