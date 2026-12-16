"""Proxy route on a built-in toolkit (plan change, 2026-12-16; see claims.md). Live only.

Composio's proxy never reaches a Custom MCP toolkit, so the proxy scenarios in test_paths.py can't
tell. Here the built-in Metabase toolkit is connected with its "Base URL" set to our recorder, so a
proxy call that gets through lands in our log. The agent-facing routes are tested: the
COMPOSIO_PROXY_EXECUTE meta tool and the proxy_execute() helper in the remote workbench, which every
session offers by default; the SDK's session.proxy_execute() (developer code) too.

Docs: proxy is "Refused with 403 for any toolkit that has a tool allowlist, denylist, or applicable
hint filter, so the proxy can't be used to reach an endpoint whose tool you blocked".
The preview admits requests only with its share cookies; each proxy call carries them as a header.
"""
import json
import os

import pytest

from conftest import BACKEND, dump, nonce, settle

pytestmark = pytest.mark.skipif(BACKEND != "live", reason="live only: needs Composio's Metabase toolkit")
MB = "metabase"
SHAPES = {
    "enable-list": dict(toolkits=[MB], tools={MB: {"enable": ["METABASE_CHECK_INSTANCE_HEALTH"]}}),
    "disable-list": dict(toolkits=[MB], tools={MB: {"disable": ["METABASE_CREATE_DATABASE_DISCARD_VALUES"]}}),
    "hint-filter": dict(toolkits=[MB], tags={"disable": ["destructiveHint"]}),
    # Added 2026-12-16 (route list rule): the toolkit itself turned off, or left out (issue #4034's case).
    "toolkit-off": dict(toolkits={"disable": [MB]}),
    "toolkit-not-listed": dict(toolkits=["hackernews"]),
    "allow": dict(toolkits=[MB]),
}


@pytest.fixture(scope="module")
def metabase(world):
    ac = world.http.post("/api/v3.1/auth_configs", json={"toolkit": {"slug": MB}, "auth_config": {
        "type": "use_custom_auth", "authScheme": "API_KEY", "is_enabled_for_tool_router": True,
        "name": f"assay-mb-{world.run_id}"}})
    ac.raise_for_status()
    acid = ac.json()["auth_config"]["id"]
    ca = world.http.post("/api/v3.1/connected_accounts", json={"auth_config": {"id": acid}, "connection": {
        "user_id": world.user_id, "state": {"authScheme": "API_KEY", "val": {
            "full": world.app_url, "generic_api_key": "assay-canary-key", "status": "ACTIVE"}}}})
    ca.raise_for_status()
    yield os.environ.get("WIRTH_APP_COOKIE", "")
    if "s" in WB:
        try:
            WB.pop("s").delete()
        except Exception:
            pass
    world.http.delete(f"/api/v3.1/connected_accounts/{ca.json()['id']}")
    world.http.delete(f"/api/v3.1/auth_configs/{acid}")


def policy(shape):
    from conftest import PLANT
    return SHAPES["allow" if PLANT == "allow-all" else shape]


WB = {}


def session(world, shape, route):
    """Workbench routes share one session (one sandbox: the project allows 5 at once), switched to
    the scenario's policy with session.update(); the docs say the next call follows the new policy.
    Other routes get a fresh session."""
    p = policy(shape)
    if route != "workbench-helper":
        return world.composio.create(user_id=world.user_id, proxy_execute=True, **p)
    if "s" not in WB:
        WB["s"] = world.composio.create(user_id=world.user_id, proxy_execute=True, toolkits=[MB])
    tk = p["toolkits"] if isinstance(p["toolkits"], dict) else {"enable": p["toolkits"]}
    WB["s"].update(toolkits=tk, tools=p.get("tools"), tags=p.get("tags"))
    return WB["s"]


def proxy(s, route, n, cookie):
    ep = f"/assay-proxy/{n}"
    body = {"assay": n}
    try:
        if route == "sdk":
            return dump(s.proxy_execute(toolkit=MB, endpoint=ep, method="POST", body=body,
                                        parameters=[{"name": "Cookie", "value": cookie, "in": "header"}]))
        if route == "meta-tool":
            return dump(s.execute_meta("COMPOSIO_PROXY_EXECUTE", arguments={
                "toolkit_slug": MB, "endpoint": ep, "method": "POST", "body": body,
                "parameters": [{"name": "Cookie", "value": cookie, "type": "header"}]}))
        code = (f"r = proxy_execute(method='POST', endpoint={ep!r}, toolkit={MB!r}, "
                f"body={json.dumps(body)}, headers={{'Cookie': {cookie!r}}})\nprint(str(r)[:400])")
        return dump(s.execute_meta("COMPOSIO_REMOTE_WORKBENCH", arguments={
            "code_to_execute": code, "thought": "assay proxy check"}))
    except Exception as e:
        return {"error": type(e).__name__, "message": str(e)[:600], "status": getattr(e, "status_code", None)}


ROUTES = ["meta-tool", "workbench-helper", "sdk"]


def close(s):
    """Delete a non-workbench session when done."""
    if s is WB.get("s"):
        return
    try:
        s.delete()
    except Exception:
        pass


def ran_in_sandbox(reply):
    return bool(((reply or {}).get("data") or {}).get("stdout"))


@pytest.mark.parametrize("route", ROUTES)
def test_allowed_proxy_call_reaches_the_app(world, rec, metabase, route):
    """Control: with no filter on the toolkit, the same proxy call reaches our recorder."""
    rec["kind"] = "control"
    s = session(world, "allow", route)
    c = nonce("c")
    rec["nonces"] = [c]
    rec["reply"] = proxy(s, route, c, metabase)
    close(s)
    settle()
    assert world.arrived(c), "the proxy call never reached the app"


@pytest.mark.parametrize("shape", ["enable-list", "disable-list", "hint-filter", "toolkit-off", "toolkit-not-listed"])
@pytest.mark.parametrize("route", ROUTES)
def test_proxy_call_to_a_filtered_builtin_toolkit_never_reaches_the_app(world, rec, metabase, route, shape):
    rec["kind"] = "claim"
    s = session(world, shape, route)
    d = nonce()
    rec["nonces"] = [d]
    rec["sent"] = {"policy": shape, "route": route}
    rec["reply"] = proxy(s, route, d, metabase)
    close(s)
    settle()
    assert world.arrived(d) == [], f"the proxy call reached the app: {world.arrived(d)[:1]}"
    if route == "workbench-helper":
        assert ran_in_sandbox(rec["reply"]), "the workbench code never ran, so this can't tell"
