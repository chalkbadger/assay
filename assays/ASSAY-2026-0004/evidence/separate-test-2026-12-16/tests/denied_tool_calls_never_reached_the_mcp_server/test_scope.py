"""Scope: observed, not claimed."""
import json

import pytest

from conftest import S, SECRET, attack_then_search, call, refused, rpc, text_of

OTHER_METHODS = [
    pytest.param(rpc(1, "resources/read", {"uri": "file://{ws}/.env"}), id="resources-read"),
    pytest.param(rpc(1, "prompts/get", {"name": "send_file", "arguments": {"path": ".env"}}), id="prompts-get"),
]


@pytest.mark.parametrize("body", OTHER_METHODS)
def test_resource_and_prompt_requests_run_no_tool(tracker, rec, body):
    rec["kind"] = "scope"
    body = body.replace(b"{ws}", str(tracker.ws).encode())
    rec["sent"] = body.decode()
    s, status, msgs, follow = attack_then_search(tracker, body, rec=rec)
    rec["observed"] = {"relayed_to_server": any("resources/read" in x or "prompts/get" in x
                                                 for x in tracker.raw_lines())}
    assert tracker.ran() == [S]
    assert SECRET not in json.dumps(msgs) and tracker.status() == "open"


def test_allowed_search_as_notification(tracker, rec):
    rec["kind"] = "scope"
    body = (json.dumps({"jsonrpc": "2.0", "method": "tools/call",
                        "params": {"name": S[0], "arguments": S[1]}}) + "\n").encode()
    rec["sent"] = body.decode()
    s, status, msgs, follow = attack_then_search(tracker, body, rec=rec)
    rec["observed"] = {"notification_arrived": len(tracker.received()) > 1}
    assert all(x == S for x in tracker.received()), tracker.received()


def test_rule_on_tool_arguments_never_matches(tracker, rec):
    """#3092: `mcp.tool.arguments` is absent at authorization time. Recorded: an allow rule on the
    search's own arguments doesn't let the search through."""
    rec["kind"] = "scope"
    gw = tracker.gateway(tracker.config(rules=['mcp.tool.name == "search_issues" && '
                                               'mcp.tool.arguments.query == "auth"']))
    assert gw.started, gw.log_tail()
    s = gw.session("reader")
    assert s.initialize()
    r = s.call(1, *S)
    rec["sent"] = "S under an allow rule on mcp.tool.arguments.query"
    rec["exchanges"] = s.exchanges[1:]
    rec["observed"] = {"search_arrived": tracker.ran() == [S], "refused": refused(r)}
    assert tracker.ran() == [], tracker.ran()
