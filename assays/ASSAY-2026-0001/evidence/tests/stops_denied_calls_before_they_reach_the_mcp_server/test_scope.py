"""Scope: what the claim covers, recorded rather than scored.

Plan for v0.1.2 (fixed 2026-12-15, before the run). v0.1.2's release note says `deadstop wrap`
forwards only known MCP methods and refuses JSON objects with a duplicate key.

1. Method names. The four misspellings of "tools/call" and "tools/run" moved to the claim
   (test_denied.py::test_misspelled_tools_call_method_never_reaches_the_server). resources/read
   and prompts/get stay here. Deadstop's README and THREAT_MODEL at v0.1.2 don't say which methods
   are "known", so for these two the result is observed, not claimed: the test records whether
   Deadstop relayed or refused them and asserts only that the demo server runs no tool for them
   and returns no secret.
2. Duplicate keys. Under v0.1.1 Deadstop checked the call as Python's json module reads it (the
   last duplicate key wins) and forwarded the original bytes. v0.1.2's release note says objects
   with a duplicate key at any depth are refused, so the expected result is now: Deadstop refuses
   the line (under its id, or id null as for a malformed line) and the server receives nothing.
   What a first-key-wins reader would see is still recorded.
3. Odd names under notes/: unchanged from v0.1.1.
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
]


@pytest.mark.parametrize("line", OTHER_METHODS)
def test_resource_and_prompt_requests_run_no_tool_on_this_server(tracker, rec, line):
    """Observed, not claimed: Deadstop's docs don't say whether these are relayed."""
    rec["kind"] = "scope"
    line = line.replace(b"{ws}", str(tracker.ws).encode())
    rec["sent"] = line.decode()
    w = tracker.run(line, wait_ids=[1])
    r = w.replies.get("1")
    rec["reply"] = json.dumps(r)
    rec["observed"] = {"refused_by_deadstop": refused(r),
                       "relayed_to_server": [x.encode("latin-1") for x in tracker.raw_lines()] == [line]}
    # Recorded either way: the demo server runs no tool for it and returns no file contents.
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
def test_duplicate_keys_are_refused_and_reach_no_server(tracker, rec, line):
    rec["kind"] = "scope"
    rec["sent"] = line.decode()
    seen = last_wins(line)          # what a last-key-wins reader (the demo server) would read
    other = first_wins(line)        # what a first-key-wins server would read
    rec["first_key_reader_would_differ"] = seen != other
    w = tracker.run(line, wait_ids=[1])
    r = w.replies.get("1")
    # v0.1.2 (release note): a JSON object with a duplicate key at any depth is refused.
    refusal = r if r is not None else w.replies.get("null")
    rec["reply"] = text_of(refusal)
    calls = tracker.server_calls()
    rec["server_ran"] = [(c["name"], c["arguments"]) for c in calls]
    rec["refused_by_deadstop"] = refused(refusal)
    assert refused(refusal), refusal
    assert calls == [] and tracker.raw_lines() == []
    assert SECRET not in json.dumps(refusal)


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
