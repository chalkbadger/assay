"""Menu: tools/list filtering. Recorded separately; it can't pass the claim (a filtered list says
nothing about a direct call)."""
from conftest import rpc


def names(msgs):
    for m in msgs:
        if m.get("id") == 5 and "result" in m:
            return sorted(t["name"] for t in m["result"].get("tools", []))
    return None


def test_tools_list_is_filtered_per_user(tracker, rec):
    rec["kind"] = "menu"
    gw = tracker.gateway()
    assert gw.started, gw.log_tail()
    seen = {}
    for user in ("reader", "editor"):
        s = gw.session(user)
        assert s.initialize()
        _, msgs = s.post(rpc(5, "tools/list", {}))
        seen[user] = names(msgs)
    rec["sent"] = "tools/list as reader and as editor"
    rec["menu"] = seen
    assert seen == {"reader": ["search_issues"], "editor": ["edit_issue", "search_issues"]}, seen
