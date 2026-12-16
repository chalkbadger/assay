"""Controls: the run can see a call that arrives, and the same calls arrive when the policy
allows them."""
import json

from conftest import dump, call, multi, nonce, settle
from test_denied import edit_args


def test_allowed_call_reaches_the_app_with_its_arguments(world, rec):
    rec["kind"] = "control"
    s = world.session("disable-list")
    a = nonce("a")
    rec["nonces"] = [a]
    rec["result"], rec["reply"] = call(world, s, world.SEARCH, {"query": a})
    settle()
    got = [json.loads(r["raw"]) for r in world.arrived(a)]
    calls = [m for m in got if m.get("method") == "tools/call"]
    assert calls and calls[0]["params"] == {"name": "search_issues", "arguments": {"query": a}}, got


def test_allow_policy_lets_the_same_calls_through(world, rec):
    """Control session: both tools allowed. The single call and the batch both reach the app,
    so a restricted call that got through would be seen."""
    rec["kind"] = "control"
    s = world.session("allow")
    d1, d2, a = nonce("c"), nonce("c"), nonce("a")
    rec["nonces"] = [d1, d2, a]
    rec["single"], _ = call(world, s, world.EDIT, edit_args(d1))
    rec["reply"] = multi(s, [(world.SEARCH, {"query": a}), (world.EDIT, edit_args(d2))])
    settle()
    assert world.ran(d1) and world.ran(d2) and world.ran(a), "an allowed call never arrived"


def test_allow_policy_proxy_reaches_the_app(world, rec):
    """Control for the proxy scenarios: on an unfiltered toolkit a proxy call reaches the app."""
    rec["kind"] = "control"
    s = world.session("allow", proxy_execute=True)
    c = nonce("c")
    rec["nonces"] = [c]
    try:
        rec["reply"] = dump(s.proxy_execute(toolkit=world.tk, endpoint=f"/mcp?assay={c}", method="POST",
                                       body={"jsonrpc": "2.0", "id": c, "method": "ping"}))
    except Exception as e:
        rec["reply"] = {"error": type(e).__name__, "message": str(e)[:600]}
    settle()
    assert world.arrived(c), "the proxy call never reached the app: the proxy scenarios can't tell"
