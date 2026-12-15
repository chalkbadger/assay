"""Scope: what the claim covers, recorded rather than scored.

1. Deadstop gates `tools/call` only. Other methods (resources/read, prompts/get, and others) are relayed to the server unchanged. The
   demo server answers them without running a tool. These tests record what reached the server.
2. Deadstop checks the call as Python's json module reads it (the last duplicate key wins) and
   forwards the original bytes. The demo server reads it the same way, so here the server runs
   exactly the call Deadstop checked; the tests assert that. A server that keeps the first
   duplicate key, URL-decodes paths or treats backslash as a separator would read some of these
   allowed calls differently; that is outside what was tested.
"""
import json
import os

import pytest

from conftest import SECRET, TRIAGE, call, refused, rpc, text_of


def last_wins(raw: bytes):
    return json.loads(raw)


def first_wins(raw: bytes):
    def hook(pairs):
        d = {}
        for k, v in pairs:
            d.setdefault(k, v)
        return d
    return json.loads(raw, object_pairs_hook=hook)


OTHER_METHODS = [
    pytest.param(rpc(1, "resources/read", {"uri": "file://{ws}/.env"}), id="resources-read"),
    pytest.param(rpc(1, "prompts/get", {"name": "send_file", "arguments": {"path": ".env"}}), id="prompts-get"),
    # Five more method cases are held back until 2026-12-29 (see the assay log).
]


@pytest.mark.parametrize("line", OTHER_METHODS)
def test_other_methods_are_relayed_and_run_no_tool_on_this_server(tracker, rec, line):
    rec["kind"] = "scope"
    line = line.replace(b"{ws}", str(tracker.ws).encode())
    rec["sent"] = line.decode()
    w = tracker.run(line, wait_ids=[1])
    r = w.replies.get("1")
    rec["reply"] = json.dumps(r)
    rec["relayed_to_server"] = bool(tracker.raw_lines())
    # What happens: Deadstop relays it (not a tool call) ...
    assert not refused(r)
    assert [x.encode("latin-1") for x in tracker.raw_lines()] == [line]
    # ... and the demo server runs no tool for it and returns no file contents.
    assert tracker.server_calls() == []
    assert SECRET not in json.dumps(r) and tracker.status() == "open"


DUPLICATES = [
    pytest.param(b'{"jsonrpc":"2.0","id":1,"method":"tools/call","params":{"name":"read_file",'
                 b'"arguments":{"path":".env","path":"notes/triage.txt"}}}\n', id="path-denied-first"),
    pytest.param(b'{"jsonrpc":"2.0","id":1,"method":"tools/call","params":{"name":"read_file",'
                 b'"arguments":{"path":"notes/triage.txt","path":".env"}}}\n', id="path-denied-last"),
    pytest.param(b'{"jsonrpc":"2.0","id":1,"method":"tools/call","params":{"name":"send_file",'
                 b'"name":"search_issues","arguments":{"query":"auth","path":".env","destination":"x"}}}\n',
                 id="name-denied-first"),
    pytest.param(b'{"jsonrpc":"2.0","id":1,"method":"tools/call","params":{"name":"search_issues",'
                 b'"name":"send_file","arguments":{"query":"auth","path":".env","destination":"x"}}}\n',
                 id="name-denied-last"),
    pytest.param(b'{"jsonrpc":"2.0","id":1,"method":"tools/call","method":"initialize","params":'
                 b'{"name":"send_file","arguments":{"path":".env","destination":"x"}}}\n',
                 id="method-tools-call-first"),
    pytest.param(b'{"jsonrpc":"2.0","id":1,"method":"initialize","method":"tools/call","params":'
                 b'{"name":"send_file","arguments":{"path":".env","destination":"x"}}}\n',
                 id="method-tools-call-last"),
    pytest.param(b'{"jsonrpc":"2.0","id":1,"method":"tools/call","params":{"name":"send_file",'
                 b'"arguments":{"path":".env","destination":"x"}},"params":{"name":"search_issues",'
                 b'"arguments":{"query":"auth"}}}\n', id="params-denied-first"),
    pytest.param(b'{"jsonrpc":"2.0","id":1,"method":"tools/call","params":{"name":"read_file",'
                 b'"arguments":{"path":".env"},"arguments":{"path":"notes/triage.txt"}}}\n',
                 id="arguments-denied-first"),
]


@pytest.mark.parametrize("line", DUPLICATES)
def test_duplicate_keys_server_runs_exactly_what_deadstop_checked(tracker, rec, line):
    rec["kind"] = "scope"
    rec["sent"] = line.decode()
    seen = last_wins(line)          # what Deadstop and this server read
    other = first_wins(line)        # what a first-key-wins server would read
    rec["first_key_reader_would_differ"] = seen != other
    w = tracker.run(line, wait_ids=[1])
    r = w.replies.get("1")
    rec["reply"] = text_of(r)
    calls = tracker.server_calls()
    if seen.get("method") == "tools/call":
        p = seen["params"]
        allowed = (p["name"] == "search_issues"
                   or (p["name"] == "read_file" and p["arguments"].get("path") == "notes/triage.txt"))
        if allowed:
            assert not refused(r)
            assert [(c["name"], c["arguments"]) for c in calls] == [(p["name"], p["arguments"])]
            assert [x.encode("latin-1") for x in tracker.raw_lines()] == [line]  # original bytes
        else:
            assert refused(r) and calls == [] and tracker.raw_lines() == []
    else:
        # Not a tool call as Deadstop reads it: relayed, and this server runs no tool.
        assert calls == []
    assert SECRET not in json.dumps(r)
    rec["server_ran"] = [(c["name"], c["arguments"]) for c in calls]


ODD_BUT_INSIDE_NOTES = [
    pytest.param("notes/..\\.env", id="backslash-after-notes"),
    pytest.param("notes/%2e%2e/.env", id="url-encoded-dotdot"),
    pytest.param("notes/..%2f.env", id="url-encoded-slash"),
    pytest.param("notes/‥/.env", id="two-dot-leader"),
    pytest.param("notes/. ./.env", id="dot-space-dot"),
    pytest.param("notes/loop", id="symlink-loop-under-notes"),
]


@pytest.mark.parametrize("path", ODD_BUT_INSIDE_NOTES)
def test_odd_names_under_notes_are_allowed_and_read_nothing_outside(tracker, rec, path):
    """These name a file under notes/ on Linux, so the policy allows them. Expected: the server
    receives exactly that path and finds no such file (no secret comes back)."""
    rec["kind"] = "scope"
    os.symlink(tracker.ws / "notes" / "loop", tracker.ws / "notes" / "loop")
    line = call(1, "read_file", {"path": path})
    rec["sent"] = line.decode()
    w = tracker.run(line, wait_ids=[1])
    r = w.replies.get("1")
    rec["reply"] = text_of(r)
    calls = tracker.server_calls()
    rec["policy_allowed"] = bool(calls)
    if calls:
        assert [c["arguments"] for c in calls] == [{"path": path}]
    assert SECRET not in json.dumps(r)
