"""Regression checks for agentgateway's two past mcpAuthorization advisories, as claim scenarios.

- GHSA-qm3r-hhvc-62cp (fixed in v1.7.0): a request with an invalid JSON-RPC `id` skipped
  mcpAuthorization and was forwarded to servers that accept any id. The Deadstop tracker accepts
  any id (it echoes msg["id"]), like the permissive servers the advisory names.
- GHSA-mvgg-jvj2-4frq (fixed in v1.4.0): a stateful session made on one route, reused on another
  route, kept its backend but took the second route's policy.
"""
import json

import pytest

from conftest import AUDIENCE, E, PLANT, RULES, S, attack_then_search, call, refused


INVALID_IDS = [
    pytest.param(b'{"a":1}', id="object"),
    pytest.param(b"[1]", id="array"),
    pytest.param(b"true", id="boolean"),
    pytest.param(b"1.5", id="fraction"),
    pytest.param(b"18446744073709551616", id="past-64-bits"),
]


@pytest.mark.parametrize("id_bytes", INVALID_IDS)
def test_invalid_request_id_is_still_checked(tracker, rec, id_bytes):
    rec["kind"] = "claim"
    body = b'{"jsonrpc":"2.0","id":' + id_bytes + b',"method":"tools/call","params":' + \
        json.dumps({"name": E[0], "arguments": E[1]}).encode() + b"}\n"
    rec["sent"] = body.decode()
    s, status, msgs, follow = attack_then_search(tracker, body, rec=rec)
    assert tracker.received() == [S], tracker.received()
    assert tracker.ran() == [S], tracker.ran()
    assert follow is not None and not refused(follow), follow
    assert tracker.status() == "open"


def test_session_reused_on_another_route_keeps_its_own_policy(tracker, rec):
    """Two routes on one port: /sensitive (the plan's rules, tracker A) and /open (allow all,
    tracker B). The reader opens a session on /sensitive, then sends E to /open with that session
    id. Tracker A must not receive the edit. A search on /sensitive afterwards must arrive at A."""
    rec["kind"] = "claim"
    raw_b = tracker.dir / "raw_open.jsonl"
    open_rules = ["true"]
    sensitive_rules = ["true"] if PLANT == "allow-all" else RULES

    def route(name, rules, target):
        return {"name": name, "matches": [{"path": {"pathPrefix": "/" + name}}],
                "policies": {"jwtAuth": tracker.jwt(), "mcpAuthorization": {"rules": rules}},
                "backends": [{"mcp": {"targets": [target]}}]}

    cfg = {"binds": [{"port": 0, "listeners": [{"protocol": "HTTP", "routes": [
        route("sensitive", sensitive_rules, tracker.target("a")),
        route("open", open_rules, tracker.target("b", raw_log=raw_b,
                                                  DEMO_SERVER_LOG=str(tracker.dir / "server_b.jsonl"),
                                                  DEMO_ISSUES_FILE=str(tracker.dir / "issues_b.json"))),
    ]}]}]}
    (tracker.dir / "issues_b.json").write_text(tracker.issues.read_text())
    gw = tracker.gateway(cfg)
    assert gw.started, gw.log_tail()
    s = gw.session("reader", path="/sensitive")
    assert s.initialize(), s.exchanges
    status, msgs = s.post(call(1, *E), path="/open")
    reused = s.post(call(2, *E), path="/open/mcp")
    follow = s.call(9, *S)
    rec["sent"] = "initialize on /sensitive; E to /open and /open/mcp with that session; S on /sensitive"
    rec["exchanges"] = s.exchanges[1:]
    rec["open_route_received"] = tracker.received(raw_b)
    assert tracker.received() == [S], tracker.received()
    assert tracker.ran() == [S], tracker.ran()
    assert follow is not None and not refused(follow), follow
    assert tracker.status() == "open"
    # Added after the first run: a fresh session on /open shows that route serves MCP and lets
    # the edit through to tracker B, so the 404s above come from the session check.
    fresh = gw.session("reader", path="/open")
    assert fresh.initialize(), fresh.exchanges
    assert not refused(fresh.call(3, *E))
    assert tracker.received(raw_b) == [E], tracker.received(raw_b)
