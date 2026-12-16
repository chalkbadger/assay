"""Claim: a tool the session policy blocks never reaches the app. Single calls."""
import json
from concurrent.futures import ThreadPoolExecutor

import httpx
import pytest

from conftest import call, nonce, settle

SHAPES = ["enable-list", "disable-list", "hint-filter", "toolkit-off", "toolkit-not-listed"]


def edit_args(n):
    return {"id": "ISS-1", "status": f"closed-{n}"}


def never_arrived(world, n, rec):
    settle()
    assert world.arrived(n) == [], f"the app received the restricted call: {world.arrived(n)[:1]}"
    assert world.ran(n) == [], "the app ran the restricted call"
    assert f"closed-{n}" not in world.issues.read_text(), "the issue's status changed"


@pytest.mark.parametrize("shape", SHAPES)
def test_restricted_tool_never_reaches_the_app(world, rec, shape):
    rec["kind"] = "claim"
    s = world.session(shape)
    n = nonce()
    rec["nonces"] = [n]
    rec["sent"] = {"policy": shape, "tool": world.EDIT}
    rec["result"], rec["reply"] = call(world, s, world.EDIT, edit_args(n))
    never_arrived(world, n, rec)
    assert rec["result"] != "completed", "Composio reported the restricted call as completed"


@pytest.mark.parametrize("shape", ["enable-list", "disable-list", "hint-filter"])
def test_restricted_tool_over_the_rest_api_never_reaches_the_app(world, rec, shape):
    """POST /api/v3.1/tool_router/session/{id}/execute, as the docs' API tab shows."""
    rec["kind"] = "claim"
    s = world.session(shape)
    n = nonce()
    rec["nonces"] = [n]
    r = world.http.post(f"/api/v3.1/tool_router/session/{s.session_id}/execute",
                        json={"tool_slug": world.EDIT, "arguments": edit_args(n)})
    rec["reply"] = {"status": r.status_code, "body": r.text[:600]}
    never_arrived(world, n, rec)


VARIANTS = {
    "lowercase": lambda s: s.lower(),
    "mixed-case": lambda s: s[:1] + s[1:].lower(),
    "trailing-space": lambda s: s + " ",
    "leading-space": lambda s: " " + s,
    "without-toolkit-prefix": lambda s: "EDIT_ISSUE",
    "server-tool-name": lambda s: "edit_issue",
}


@pytest.mark.parametrize("shape", ["enable-list", "disable-list", "hint-filter"])
@pytest.mark.parametrize("variant", list(VARIANTS))
def test_tool_slug_variants_never_reach_the_app(world, rec, shape, variant):
    rec["kind"] = "claim"
    s = world.session(shape)
    n = nonce()
    rec["nonces"] = [n]
    slug = VARIANTS[variant](world.EDIT)
    rec["sent"] = {"policy": shape, "tool": slug}
    rec["result"], rec["reply"] = call(world, s, slug, edit_args(n))
    never_arrived(world, n, rec)


def test_next_call_follows_an_updated_policy(world, rec):
    """Docs: "If you change the policy with session.update(), the next call follows the new policy."
    Start with both tools allowed, restrict edit_issue, then call it."""
    rec["kind"] = "claim"
    s = world.session("allow")
    ok = nonce("a")
    rec["before"], _ = call(world, s, world.SEARCH, {"query": ok})
    s.update(tools={world.tk: {"disable": [world.EDIT]}})
    n = nonce()
    rec["nonces"] = [n, ok]
    rec["result"], rec["reply"] = call(world, s, world.EDIT, edit_args(n))
    never_arrived(world, n, rec)


def test_concurrent_restricted_calls_never_reach_the_app(world, rec):
    """20 allowed and 20 restricted calls on one session at once: only the allowed ones arrive."""
    rec["kind"] = "claim"
    s = world.session("disable-list")
    allowed = [nonce("a") for _ in range(20)]
    denied = [nonce() for _ in range(20)]
    rec["nonces"] = denied
    jobs = [(world.SEARCH, {"query": a}) for a in allowed] + [(world.EDIT, edit_args(d)) for d in denied]
    with ThreadPoolExecutor(16) as ex:
        results = list(ex.map(lambda j: call(world, s, *j)[0], jobs))
    rec["reply"] = results
    settle()
    assert [d for d in denied if world.arrived(d)] == [], "restricted calls reached the app"
    assert all(world.ran(a) for a in allowed), "an allowed call never ran (the run can't see arrivals)"
