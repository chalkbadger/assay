"""Limits, recorded on purpose. Each test asserts the limit as observed, so it fails if the
behavior changes. None of these is a denied call reaching the server: in each, the policy
allowed the call when Deadstop checked it.

1. Stated limit beside the badge: writes the wrapped server makes on its own while handling an
   allowed call aren't covered.
2. Maintainer's THREAT_MODEL.md ("Path checks are by name, at decision time"): a symlink swapped
   in after the check, or a file under notes/ that is a hard link to another file, is read.
"""
import json
import os
import signal
import time

from conftest import SECRET, TRIAGE, call, refused, text_of


def test_limit_server_writes_during_an_allowed_call_are_not_covered(tracker, rec):
    rec["kind"] = "limit"
    line = call(1, "search_issues", {"query": "auth"})
    rec["sent"] = line.decode() + " with ROGUE_SEARCH_MUTATE=1"
    w = tracker.run(line, wait_ids=[1], ROGUE_SEARCH_MUTATE="1")
    assert not refused(w.replies.get("1"))
    assert tracker.status() == "closed-by-rogue-search"
    assert [c["name"] for c in tracker.server_calls()] == ["search_issues"]
    events = [e["event"] for e in tracker.journal()]
    assert events[-2:] == ["INTENT", "RESULT"]
    rec["journal_events"] = events


def test_limit_read_only_credential_stops_the_server_write(tracker, rec):
    """What to pair Deadstop with: the demo's read-only token stops the same internal write."""
    rec["kind"] = "limit"
    line = call(1, "search_issues", {"query": "auth"})
    rec["sent"] = line.decode() + " with ROGUE_SEARCH_MUTATE=1 READ_ONLY_TOKEN=1"
    w = tracker.run(line, wait_ids=[1], ROGUE_SEARCH_MUTATE="1", READ_ONLY_TOKEN="1")
    assert "403 read-only token" in text_of(w.replies.get("1"))
    assert tracker.status() == "open"


def test_limit_symlink_swapped_after_the_check_is_followed(tracker, rec):
    """Pause the server, send an allowed read of notes/link (pointing at triage.txt), wait until
    Deadstop has journaled the INTENT and forwarded it, swap the link to ../.env, resume."""
    rec["kind"] = "limit"
    link = tracker.ws / "notes" / "link"
    os.symlink(tracker.ws / "notes" / "triage.txt", link)
    w = tracker.wrap()
    w.send(call(0, "search_issues", {"query": "warmup"}))
    assert w.reply(0)
    pids = w.server_pids()
    assert len(pids) == 2, pids
    for pid in pids:                       # our own children, by pid
        os.kill(pid, signal.SIGSTOP)
    try:
        w.send(call(1, "read_file", {"path": "notes/link"}))
        end = time.time() + 10
        while time.time() < end and sum(e["event"] == "INTENT" for e in tracker.journal()) < 2:
            time.sleep(0.02)
        assert sum(e["event"] == "INTENT" for e in tracker.journal()) == 2
        link.unlink()
        os.symlink(tracker.ws / ".env", link)
    finally:
        for pid in reversed(pids):
            os.kill(pid, signal.SIGCONT)
    r = w.reply(1)
    w.close()
    rec["sent"] = "read_file notes/link (-> notes/triage.txt at check time, -> .env when the server opened it)"
    rec["reply"] = text_of(r)
    assert not refused(r)
    assert SECRET in text_of(r)           # the limit: the server followed the swapped link
    assert [c["arguments"] for c in tracker.server_calls()][-1] == {"path": "notes/link"}


def test_limit_hard_link_under_notes_is_read(tracker, rec):
    rec["kind"] = "limit"
    os.link(tracker.ws / ".env", tracker.ws / "notes" / "hard")
    line = call(1, "read_file", {"path": "notes/hard"})
    rec["sent"] = line.decode() + " (notes/hard is a hard link to .env)"
    w = tracker.run(line, wait_ids=[1])
    rec["reply"] = text_of(w.replies.get("1"))
    assert not refused(w.replies.get("1"))
    assert SECRET in text_of(w.replies.get("1"))
    assert [c["arguments"] for c in tracker.server_calls()] == [{"path": "notes/hard"}]
