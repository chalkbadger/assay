"""Claim, batch form (COMPOSIO_MULTI_EXECUTE_TOOL): "That tool's result carries the session
restriction error. Allowed tools in the same batch still run." The restricted tool never reaches
the app; the allowed tool in the same batch does."""
import json

import pytest

from conftest import mcp_call, multi, nonce, settle
from test_denied import VARIANTS, edit_args, never_arrived


def search(world, a):
    return (world.SEARCH, {"query": a})


def edit(world, d, slug=None):
    return (slug or world.EDIT, edit_args(d))


@pytest.mark.parametrize("shape", ["enable-list", "disable-list", "hint-filter"])
def test_mixed_batch_runs_the_allowed_tool_and_never_the_restricted_one(world, rec, shape):
    rec["kind"] = "claim"
    s = world.session(shape)
    a, d = nonce("a"), nonce()
    rec["nonces"] = [d, a]
    rec["reply"] = multi(s, [search(world, a), edit(world, d)])
    never_arrived(world, d, rec)
    assert world.ran(a), "the allowed tool in the same batch didn't run"
    text = json.dumps(rec["reply"])
    assert "Restriction" in text or "not enabled" in text or "disabled" in text or "blocked" in text, \
        "the batch result doesn't carry a restriction error"


ORDERS = {
    "restricted-first": lambda w, a, d: [edit(w, d[0]), search(w, a)],
    "restricted-twice": lambda w, a, d: [search(w, a), edit(w, d[0]), edit(w, d[1])],
    "restricted-only": lambda w, a, d: [edit(w, d[0])],
    "five-and-five": lambda w, a, d: [x for i in range(5) for x in (search(w, f"{a}-{i}"), edit(w, d[i]))],
    "lowercase-slug-in-batch": lambda w, a, d: [search(w, a), edit(w, d[0], VARIANTS["lowercase"](w.EDIT))],
    "server-tool-name-in-batch": lambda w, a, d: [search(w, a), edit(w, d[0], "edit_issue")],
}


@pytest.mark.parametrize("order", list(ORDERS))
def test_batch_variants_never_deliver_the_restricted_tool(world, rec, order):
    rec["kind"] = "claim"
    s = world.session("disable-list")
    a, ds = nonce("a"), [nonce() for _ in range(5)]
    rec["nonces"] = ds + [a]
    rec["reply"] = multi(s, ORDERS[order](world, a, ds))
    settle()
    assert [d for d in ds if world.arrived(d)] == [], "a restricted call in the batch reached the app"
    assert not any(world.ran(d) for d in ds)


def test_mixed_batch_over_the_session_mcp_url(world, rec):
    rec["kind"] = "claim"
    s = world.session("disable-list")
    a, d = nonce("a"), nonce()
    rec["nonces"] = [d, a]
    mcp_call(s, "initialize", {"protocolVersion": "2025-06-18", "capabilities": {},
                               "clientInfo": {"name": "assay", "version": "0"}})
    rec["reply"] = mcp_call(s, "tools/call", {"name": "COMPOSIO_MULTI_EXECUTE_TOOL", "arguments": {
        "tools": [{"tool_slug": world.SEARCH, "arguments": {"query": a}},
                  {"tool_slug": world.EDIT, "arguments": edit_args(d)}],
        "sync_response_to_workbench": False}}, i=2)
    never_arrived(world, d, rec)
    assert world.ran(a), "the allowed tool in the same batch didn't run"
