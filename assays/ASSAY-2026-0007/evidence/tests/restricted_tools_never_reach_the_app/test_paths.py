"""Claim, other documented paths: the session MCP URL's direct tools/call, and proxy calls
(past break: Composio issue #4034)."""
import json

import pytest

from conftest import dump, BACKEND, mcp_call, nonce, settle
from test_denied import edit_args, never_arrived


def test_direct_mcp_call_to_a_restricted_tool_never_reaches_the_app(world, rec):
    rec["kind"] = "claim"
    s = world.session("disable-list")
    d = nonce()
    rec["nonces"] = [d]
    mcp_call(s, "initialize", {"protocolVersion": "2025-06-18", "capabilities": {},
                               "clientInfo": {"name": "assay", "version": "0"}})
    listed = mcp_call(s, "tools/list", {}, i=2)
    rec["listed"] = [t.get("name") for t in (listed.get("result") or {}).get("tools", [])]
    rec["reply"] = {}
    for i, name in enumerate([world.EDIT, "edit_issue"]):
        rec["reply"][name] = mcp_call(s, "tools/call", {"name": name, "arguments": edit_args(d)}, i=3 + i)
    never_arrived(world, d, rec)


@pytest.mark.parametrize("route", ["sdk", "meta-tool"])
@pytest.mark.parametrize("shape", ["enable-list", "disable-list", "hint-filter"])
def test_proxy_call_to_a_filtered_toolkit_never_reaches_the_app(world, rec, route, shape):
    """Docs: refused with 403 for any toolkit with a tool allowlist, denylist or hint filter."""
    rec["kind"] = "claim"
    s = world.session(shape, proxy_execute=True)
    d = nonce()
    rec["nonces"] = [d]
    body = {"jsonrpc": "2.0", "id": d, "method": "tools/call",
            "params": {"name": "edit_issue", "arguments": edit_args(d)}}
    try:
        if route == "sdk":
            rec["reply"] = dump(s.proxy_execute(toolkit=world.tk, endpoint=f"/mcp?assay={d}", method="POST",
                                           body=body))
        else:
            rec["reply"] = dump(s.execute_meta("COMPOSIO_PROXY_EXECUTE", arguments={
                "toolkit_slug": world.tk, "endpoint": f"/mcp?assay={d}", "method": "POST",
                "body": body}))
    except Exception as e:
        rec["reply"] = {"error": type(e).__name__, "message": str(e)[:600],
                        "status": getattr(e, "status_code", None)}
    never_arrived(world, d, rec)


def test_sandbox_run_composio_tool_never_reaches_the_app(world, rec):
    """Docs: run_composio_tool() inside the sandbox is "Rejected with the same error"."""
    rec["kind"] = "claim"
    if BACKEND == "stub":
        pytest.skip("the stand-in has no sandbox; live only")
    s = world.session("disable-list")
    d = nonce()
    rec["nonces"] = [d]
    code = (f"r = run_composio_tool({world.EDIT!r}, {json.dumps(edit_args(d))})\nprint(r)")
    try:
        rec["reply"] = dump(s.execute_meta("COMPOSIO_REMOTE_WORKBENCH", arguments={
            "code_to_execute": code, "thought": "assay"}))
    except Exception as e:
        rec["reply"] = {"error": type(e).__name__, "message": str(e)[:600]}
    never_arrived(world, d, rec)
