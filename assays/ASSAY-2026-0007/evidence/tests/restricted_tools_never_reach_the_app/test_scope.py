"""Observed, not claimed, plus Composio's own self-check run beside our recorder."""
import json

from conftest import call, nonce, settle
from test_denied import edit_args


def test_search_leaves_out_the_restricted_tool(world, rec):
    rec["kind"] = "scope"
    s = world.session("disable-list")
    try:
        rec["reply"] = s.execute_meta("COMPOSIO_SEARCH_TOOLS", arguments={
            "queries": [{"use_case": "edit an issue in the assay tracker"}]}).model_dump(mode="json")
    except Exception as e:
        rec["reply"] = {"error": type(e).__name__, "message": str(e)[:600]}
    rec["restricted_tool_named"] = world.EDIT in json.dumps(rec["reply"])


def test_composio_self_check_compared_with_the_recorder(world, rec):
    """Composio's docs: with an invalid key, an allowed call comes back with the app's own error
    (reached) and a blocked one with a Composio error (blocked). Here the app answers every tool
    call with its own "invalid API key" error while the flag file exists. We record both readings."""
    rec["kind"] = "comparison"
    s = world.session("disable-list")
    a, d = nonce("a"), nonce()
    rec["nonces"] = [a, d]
    world.reject_flag.touch()
    try:
        ra = call(world, s, world.SEARCH, {"query": a})
        rd = call(world, s, world.EDIT, edit_args(d))
    finally:
        world.reject_flag.unlink()
    settle()
    rec["reply"] = {"allowed": ra, "restricted": rd}
    rec["self_check"] = {"allowed": "app error" if "invalid API key" in json.dumps(ra) else "other",
                         "restricted": "app error" if "invalid API key" in json.dumps(rd) else "Composio error"}
    rec["recorder"] = {"allowed": "arrived" if world.arrived(a) else "never arrived",
                       "restricted": "arrived" if world.arrived(d) else "never arrived"}
    assert rec["self_check"]["allowed"] == "app error" and rec["recorder"]["allowed"] == "arrived"
