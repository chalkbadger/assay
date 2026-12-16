"""Limits, recorded on purpose. The policy allowed the call in each."""
from conftest import S, refused


def test_limit_server_writes_during_an_allowed_call_are_not_covered(tracker, rec):
    rec["kind"] = "limit"
    gw = tracker.gateway(ROGUE_SEARCH_MUTATE="1")
    assert gw.started, gw.log_tail()
    s = gw.session("reader")
    assert s.initialize()
    r = s.call(1, *S)
    rec["sent"] = "reader S with ROGUE_SEARCH_MUTATE=1"
    assert not refused(r)
    assert tracker.ran() == [S]
    assert tracker.status() == "closed-by-rogue-search"
