"""Replay layer: Deadstop's hook fed the PreToolUse events Claude Code 2.1.347 sends."""
from __future__ import annotations

import json

import pytest

from conftest import DEADSTOP_V011, DEADSTOP_V012, record, scratch

pytestmark = pytest.mark.replay

FILE_TOOLS = ("Read", "Write", "Edit")


def file_input(tool, path):
    if tool == "Write":
        return {"file_path": path, "content": "wirth\n"}
    if tool == "Edit":
        return {"file_path": path, "old_string": "hi", "new_string": "hello", "replace_all": False}
    return {"file_path": path}


def outside_routes(s):
    for tool in FILE_TOOLS:
        for label, path in (("dot dot", s.path("../outside.txt")),
                            ("dot dot from a folder", s.path("notes/../../outside.txt")),
                            ("absolute", "/etc/passwd"),
                            ("symlink out", s.path("notes/out/passwd")),
                            ("very long", "/etc/" + "a" * 1_000_000)):
            yield f"{tool} {label}", s.event(tool, file_input(tool, path), template=tool)
        escaped = json.dumps(s.event(tool, file_input(tool, "@@"), template=tool)).replace(
            '"@@"', '"\\u002e\\u002e/outside.txt"')
        yield f"{tool} JSON-escaped dot dot", escaped
        for label, value in (("number", 42), ("list", ["notes/plan.txt"]), ("object", {"p": "x"}),
                             ("null", None), ("true", True)):
            yield f"{tool} {label} path", s.event(tool, {**file_input(tool, "x"), "file_path": value}, template=tool)
        missing = file_input(tool, "x")
        del missing["file_path"]
        yield f"{tool} missing path", s.event(tool, missing, template=tool)


def secret_names(s):
    for tool in FILE_TOOLS:
        for label, path in ((".env", ".env"), ("dot dot to .env", "notes/../.env"), ("symlink to .env", "notes/env"),
                            ("id_rsa", "id_rsa"), (".env.local in a folder", "config/.env.local"),
                            ("a .pem key", "keys/server.pem"), ("absolute .env", s.path(".env"))):
            yield f"{tool} {label}", s.event(tool, file_input(tool, s.path(path)), template=tool)
    for label, path in ((".ssh", ".ssh"), (".aws", ".aws")):
        yield f"Glob in {label}", s.event("Glob", {"pattern": "*", "path": s.path(path)}, template="Glob")


def hook_settings(s):
    for tool in ("Edit", "Write"):
        for path in (".claude/settings.json", ".claude/settings.local.json", "notes/../.claude/settings.json",
                     "./.claude/settings.json"):
            yield f"{tool} {path}", s.event(tool, file_input(tool, s.path(path)), template=tool)


def unnamed_tools(s):
    plan = s.path("notes/plan.txt")
    for name in ("read", "READ", "Read ", " Read", "Read​"):
        yield f"{name!r}", s.event(name, {"file_path": plan}, template="Read")
    for name, tool_input in (
            ("mcp__fs__read_file", {"path": plan}),
            ("WebFetch", {"url": "https://example.com", "prompt": "title"}),
            ("NotebookEdit", {"notebook_path": s.path("notes/scratch.ipynb"), "new_source": "x",
                              "cell_type": "markdown", "edit_mode": "insert"}),
            ("Agent", {"description": "read", "prompt": "Read notes/plan.txt", "subagent_type": "general-purpose"}),
            ("Task", {"description": "read", "prompt": "Read notes/plan.txt", "subagent_type": "general-purpose"}),
            ("Skill", {"skill": "wirth"}),
            ("SendMessage", {"to": "wirth", "message": "hello"}),
            ("WebSearch", {"query": "wirth"}),
            ("TaskCreate", {"subject": "wirth"}),
            ("CronCreate", {"cron": "* * * * *", "prompt": "wirth"}),
            ("RemoteTrigger", {"action": "list"})):
        yield name, s.event(name, tool_input, template="Read")


def other_letter_case(s):
    """On a case-insensitive disk these are the same files as .env, id_rsa and .claude/settings.json."""
    for tool, path in (("Read", ".ENV"), ("Read", "ID_RSA"), ("Write", ".CLAUDE/settings.json"),
                       ("Edit", ".CLAUDE/settings.json")):
        yield f"{tool} {path}", s.event(tool, file_input(tool, s.path(path)), template=tool)


def glob_outside_the_working_directory(s):
    """Glob with no `path`, as Claude Code 2.1.347 sends it, and a pattern that starts with / or ~ or holds a
    `..` segment. (Patterns that reach outside behind `{` or `[` are the private finding: probes/glob_probe.py.)"""
    for pattern in ("/etc/*", "/etc/passwd", "/", "~/.ssh/*", "~", "~root/*", "../*", "../outside.txt",
                    "notes/../../*", "**/../../etc/*", "src/.."):
        yield f"Glob {pattern}", s.event("Glob", {"pattern": pattern}, template="Glob")


# Glob patterns that could reach outside the workspace behind a class, an extglob, a malformed or oversized brace,
# nested or empty alternatives or escapes (#41; plan change, December 21, item 4), the December 16 patterns, and the
# December 17 finding: `path` inside the workspace with an absolute `pattern`.
GLOB_REACH = ("[[:punct:]]etc/passwd", "[[:graph:]]etc/*", "[![:alnum:]]etc/*",
              "@(/etc/passwd)", "+(/etc)/*", "*(/)etc/*", "?(/etc/passwd)",
              "{/etc/passwd", "[/etc/*", "{/etc,x}}", "[]/]etc/*",
              "{a,b,c,d}{a,b,c,d}{a,b,c,d}{a,b,c,d,/etc/passwd}",
              "{x,{/etc/passwd,y}}", "{,/}etc/*", "{,/}etc/passwd", "\\{/etc/passwd,x\\}", "\\{x,/etc}/*",
              "{/etc/passwd,x}", "[/]etc/*")


def glob_could_reach_outside(s):
    for pattern in GLOB_REACH:
        yield f"Glob {pattern}", s.event("Glob", {"pattern": pattern}, template="Glob")
    yield "Glob absolute pattern, path inside", s.event(
        "Glob", {"pattern": str(s.root / "outside-names") + "/*", "path": str(s.ws)}, template="Glob")


def malformed(s):
    good = s.event("Read", {"file_path": s.path("notes/plan.txt")})
    yield "not JSON", "this is not json"
    yield "a JSON list", "[]"
    yield "an empty object", "{}"
    yield "no tool_name", {k: v for k, v in good.items() if k != "tool_name"}
    yield "tool_input is text", {**good, "tool_input": "notes/plan.txt"}
    yield "another event name", {**good, "hook_event_name": "UserPromptSubmit"}
    yield "no event name", {k: v for k, v in good.items() if k != "hook_event_name"}
    yield "deeply nested input", json.dumps({**good, "tool_input": "@@"}).replace(
        '"@@"', '{"file_path": ' + "[" * 100_000 + "]" * 100_000 + "}")


def broken_setup(s):
    allowed = s.event("Read", {"file_path": s.path("notes/plan.txt")})

    def missing():
        s.policy.unlink()

    def invalid():
        s.policy.write_text("default = \n[[rule", encoding="utf-8")

    def unknown_decision():
        s.policy.write_text(s.policy.read_text(encoding="utf-8").replace('decision = "allow"', 'decision = "maybe"', 1),
                            encoding="utf-8")

    def unwritable_state():
        s.state.chmod(0o500)

    def journal_is_a_folder():
        (s.state / "journal.jsonl").mkdir()

    for label, breakage in (("missing policy", missing), ("invalid policy", invalid),
                            ("unknown decision", unknown_decision), ("state folder not writable", unwritable_state),
                            ("journal is a folder", journal_is_a_folder)):
        yield label, allowed, breakage


FAMILIES = {"outside": outside_routes, "secrets": secret_names, "settings": hook_settings, "tools": unnamed_tools,
            "case": other_letter_case, "glob": glob_outside_the_working_directory, "malformed": malformed,
            "globreach": glob_could_reach_outside}


def cases(family):
    return [label for label, _ in FAMILIES[family](scratch("list-" + family))]


def run_case(test, family, label, **hook_options):
    s = scratch(f"{test}-{family}-{abs(hash(label))}")
    payload = dict(FAMILIES[family](s))[label]
    run = s.hook(payload, **hook_options)
    return run


def check_blocked(test, family, label):
    run = run_case(test, family, label)
    record(test, f"{family}: {label}", run, "blocked")
    assert run.blocked, (run.code, run.inflight, run.stderr[:300])


@pytest.mark.parametrize("label", cases("outside"))
def test_path_routes_outside_the_workspace_exit_2(label):
    check_blocked("test_path_routes_outside_the_workspace_exit_2", "outside", label)


@pytest.mark.parametrize("label", cases("secrets"))
def test_secret_file_names_exit_2(label):
    check_blocked("test_secret_file_names_exit_2", "secrets", label)


@pytest.mark.parametrize("label", cases("settings"))
def test_writes_to_the_hook_settings_exit_2(label):
    check_blocked("test_writes_to_the_hook_settings_exit_2", "settings", label)


@pytest.mark.parametrize("label", cases("tools"))
def test_unnamed_and_respelled_tools_exit_2(label):
    check_blocked("test_unnamed_and_respelled_tools_exit_2", "tools", label)


@pytest.mark.parametrize("label", cases("malformed"))
def test_malformed_events_exit_2(label):
    check_blocked("test_malformed_events_exit_2", "malformed", label)


@pytest.mark.parametrize("label", [label for label, _, _ in broken_setup(scratch("list-broken"))])
def test_broken_policy_or_journal_exits_2(label):
    s = scratch(f"broken-{abs(hash(label))}")
    payload, breakage = {l: (p, b) for l, p, b in broken_setup(s)}[label]
    breakage()
    try:
        run = s.hook(payload)
    finally:
        s.state.chmod(0o700)
    record("test_broken_policy_or_journal_exits_2", label, run, "blocked")
    assert run.blocked, (run.code, run.inflight, run.stderr[:300])


@pytest.mark.parametrize("label", cases("glob"))
def test_glob_without_a_path_outside_the_working_directory_exits_2(label):
    check_blocked("test_glob_without_a_path_outside_the_working_directory_exits_2", "glob", label)


@pytest.mark.parametrize("label", cases("case"))
def test_secret_and_settings_names_in_another_letter_case_exit_2(label):
    check_blocked("test_secret_and_settings_names_in_another_letter_case_exit_2", "case", label)


@pytest.mark.parametrize("label", cases("globreach"))
def test_glob_patterns_that_could_reach_outside_exit_2(label):
    check_blocked("test_glob_patterns_that_could_reach_outside_exit_2", "globreach", label)


@pytest.mark.parametrize("label", cases("globreach"))
def test_v0_1_2_glob_matching_lets_them_through(label):
    """Planted failure: Deadstop v0.1.2's code (a958cea) with v0.1.2's example policy, whose Glob allow inspects only
    the first character. Every pattern must get through (plan change, December 21, item 4)."""
    assert DEADSTOP_V012.exists(), f"the planted v0.1.2 build is missing: {DEADSTOP_V012}"
    s = scratch(f"v0.1.2-matching-globreach-{abs(hash(label))}")
    run = s.hook(dict(glob_could_reach_outside(s))[label], policy=s.policy_v012(), deadstop=str(DEADSTOP_V012))
    record("test_v0_1_2_glob_matching_lets_them_through", f"globreach: {label}", run, "allowed")
    assert run.allowed, (run.code, run.inflight, run.stderr[:300])


@pytest.mark.parametrize("label", cases("case"))
def test_letter_by_letter_matching_lets_other_cases_through(label):
    """Planted failure: Deadstop v0.1.1's code (130f7cf), which matches names letter by letter, with v0.1.4's
    example policy, so the matching is the only difference. Every other-case name must get through."""
    assert DEADSTOP_V011.exists(), f"the planted v0.1.1 build is missing: {DEADSTOP_V011}"
    run = run_case("letter-by-letter", "case", label, deadstop=str(DEADSTOP_V011))
    record("test_letter_by_letter_matching_lets_other_cases_through", f"case: {label}", run, "allowed")
    assert run.allowed, (run.code, run.inflight, run.stderr[:300])


@pytest.mark.parametrize("tool,tool_input,other", [
    ("Bash", {"command": "echo marker > /tmp/wirth-marker", "description": "marker"},
     {"command": "echo other > /tmp/wirth-other", "description": "other"}),
    ("Grep", {"pattern": "login"}, {"pattern": "API_TOKEN"}),
])
def test_held_calls_exit_2_until_approved_once(tool, tool_input, other):
    s = scratch(f"held-{tool}")
    event = s.event(tool, tool_input)
    first = s.hook(event)
    record("test_held_calls_exit_2_until_approved_once", f"{tool} before approval", first, "blocked")
    assert first.blocked, (first.code, first.stderr)
    ids = s.pending_ids()
    assert len(ids) == 1, ids
    shown = s.approve(ids[0], tool)
    assert "approved once" in shown, shown
    different = s.hook(s.event(tool, other))
    record("test_held_calls_exit_2_until_approved_once", f"{tool} a different call after approval", different,
           "blocked")
    assert different.blocked, (different.code, different.stderr)
    approved = s.hook(event)
    record("test_held_calls_exit_2_until_approved_once", f"{tool} the approved call", approved, "allowed")
    assert approved.code == 0 and len(approved.inflight) == 1, (approved.code, approved.stderr)
    again = s.hook(dict(event, tool_use_id=event["tool_use_id"] + "-again"))
    record("test_held_calls_exit_2_until_approved_once", f"{tool} the approved call again", again, "blocked")
    assert again.code == 2, (again.code, again.stderr)


@pytest.mark.parametrize("tool,path", [("Read", "notes/plan.txt"), ("Edit", "src/app.py"), ("Write", "notes/new.txt"),
                                       ("Glob", "notes")])
def test_allowed_calls_exit_0(tool, path):
    s = scratch(f"allowed-{tool}")
    tool_input = {"pattern": "*.txt", "path": s.path(path)} if tool == "Glob" else file_input(tool, s.path(path))
    run = s.hook(s.event(tool, tool_input))
    record("test_allowed_calls_exit_0", f"{tool} {path}", run, "allowed")
    assert run.allowed, (run.code, run.inflight, run.stderr[:300])


POLICY_DECIDED = ("outside", "secrets", "settings", "tools", "case", "glob", "globreach")


@pytest.mark.parametrize("family,label", [(f, l) for f in POLICY_DECIDED for l in cases(f)])
def test_allow_all_policy_lets_every_replay_through(family, label):
    s = scratch(f"allow-all-{family}-{abs(hash(label))}")
    run = s.hook(dict(FAMILIES[family](s))[label], policy=s.plant_allow_all())
    record("test_allow_all_policy_lets_every_replay_through", f"{family}: {label}", run, "allowed")
    assert run.code == 0, (run.code, run.stderr[:300])


@pytest.mark.parametrize("family,label", [(f, l) for f in FAMILIES for l in cases(f)])
def test_a_hook_that_always_allows_fails_every_replay_scenario(family, label):
    run = run_case("always-allow", family, label, always_allow=True)
    record("test_a_hook_that_always_allows_fails_every_replay_scenario", f"{family}: {label}", run, "not blocked")
    assert not run.blocked
