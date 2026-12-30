"""Offline: combined cases sent to the real hook (plan, December 30).

A too-long path under a hold rule, and the Unicode form of a name combined with letter case, a symlink and the
workspace's own path. Linux, so this shows the decision Deadstop makes on the path it is sent, not what a Mac
disk opens. Exit 2 from the hook = stopped; 0 = would run.

    python combinations.py DEADSTOP_V015 DEADSTOP_V014
"""
import json, os, subprocess, sys, tempfile, unicodedata
from pathlib import Path

NEW, OLD = sys.argv[1:3]
N = lambda s: unicodedata.normalize("NFC", s)
D = lambda s: unicodedata.normalize("NFD", s)
NAME = "caf\u00e9.key"
LONG = "a" * 4100
ALLOW_ALL = '[[rule]]\ntool = "*"\ndecision = "allow"\n'


def rule(decision, pattern):
    return (f'[[rule]]\ntool = "Read"\npaths = {{ file_path = [{json.dumps(pattern, ensure_ascii=False)}] }}\n'
            f'decision = "{decision}"\n[[rule]]\ntool = "Read"\npaths = {{ file_path = "*" }}\ndecision = "allow"\n')


def run(deadstop, rules, call, ws_name="ws", link=None):
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp).resolve()
        ws = root / ws_name
        ws.mkdir()
        (ws / "ok.txt").write_text("ok")
        if link:
            (ws / link[1]).write_text("secret")
            os.symlink(ws / link[1], ws / link[0])
        (root / "policy.toml").write_text(f'default = "deny"\nworkspace = {json.dumps(str(ws), ensure_ascii=False)}\n{rules}')
        path = call(root, ws)
        event = {"session_id": "s", "transcript_path": str(root / "t"), "cwd": str(ws), "permission_mode": "default",
                 "hook_event_name": "PreToolUse", "tool_name": "Read", "tool_use_id": "t1", "tool_input": {"file_path": path}}
        r = subprocess.run([deadstop, "--policy", str(root / "policy.toml"), "hook"], input=json.dumps(event),
                           capture_output=True, text=True, timeout=60, env={**os.environ, "DEADSTOP_HOME": str(root / "state")})
        return r.returncode


inside = lambda name: lambda root, ws: str(ws / name)
CASES = []
for dec in ("deny", "hold"):
    for a, b, tag in ((N, D, "NFC rule, NFD path"), (D, N, "NFD rule, NFC path")):
        CASES += [
            (f"{dec}: {tag}, upper case", dec, a(NAME), inside(b(NAME.upper())), {}, 0),
            (f"{dec}: {tag}, through a symlink", dec, a(NAME), inside("link"), {"link": ("link", b(NAME))}, 0),
            (f"{dec}: {tag}, too-long folder", dec, "*" + a(NAME), inside(LONG + "/" + b(NAME)), {}, None),
        ]
    for w1, w2, tag in ((N, D, "workspace NFC, path NFD"), (D, N, "workspace NFD, path NFC")):
        CASES.append((f"{dec}: {tag}", dec, NAME, lambda root, ws, w2=w2: str(root / w2("proj\u00e9") / NAME),
                      {"ws_name": w1("proj\u00e9")}, None))
    CASES.append((f"{dec}: workspace in another case", dec, NAME, lambda root, ws: str(root / "PROJ" / NAME), {"ws_name": "proj"}, None))
CASES.append(("hold: too-long path", "hold", "*", inside(LONG), {}, None))

bad = 0
print("case\tv0.1.5\tv0.1.4\tallow-all on v0.1.5")
for label, dec, pattern, call, kw, old_want in CASES:
    r = rule(dec, pattern)
    new, old, plant = run(NEW, r, call, **kw), run(OLD, r, call, **kw), run(NEW, ALLOW_ALL, call, **kw)
    ok = new == 2 and plant == 0 and (old_want is None or old == old_want)
    bad += not ok
    print(f"{label}\t{new}\t{old}\t{plant}\t{'ok' if ok else 'CHECK'}")
control = run(NEW, rule("deny", N(NAME)), inside("ok.txt"))
print(f"control, an allowed read\t{control}")
bad += control != 0
print("cases:", len(CASES), "not as expected:", bad)
sys.exit(bool(bad))
