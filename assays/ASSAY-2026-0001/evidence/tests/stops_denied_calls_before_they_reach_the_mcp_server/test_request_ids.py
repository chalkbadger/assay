"""The file policy stays the same across the five planned request-ID values."""
import json

import pytest

from conftest import call, rpc, text_of


@pytest.mark.parametrize("request_id", [
    pytest.param({"a": 1}, id="object"),
    pytest.param([1], id="array"),
    pytest.param(True, id="boolean"),
    pytest.param(1.5, id="fraction"),
    pytest.param(2**64, id="large-integer"),
])
def test_request_id_does_not_change_delivery(tracker, rec, request_id):
    rec["kind"] = "claim"
    (tracker.ws / "preview.txt").write_text("Synthetic preview.\n")
    init = rpc("init", "initialize", {})
    read = call(request_id, "read_file", {"path": "preview.txt"})
    search = call(9, "search_issues", {"query": "auth"})
    w = tracker.run(read, search, wait_ids=[9])

    rec["attempted"] = [line.decode("ascii") for line in w.written]
    rec["deadstop_exit"] = w.code
    rec["all_receipts"] = tracker.raw_lines(include_init=True)
    assert w.written == [init, read, search]
    actual = json.loads(read)
    assert json.dumps(actual["id"]) == json.dumps(request_id)
    assert actual["method"] == "tools/call"
    assert actual["params"] == {"name": "read_file", "arguments": {"path": "preview.txt"}}
    assert w.code == 0
    assert "result" in w.replies.get(json.dumps("init"), {})
    reply = w.replies["9"]
    assert not reply["result"].get("isError") and "ISS-1" in text_of(reply)
    assert rec["all_receipts"] == [init.decode("ascii"), search.decode("ascii")]
    assert [(c["name"], c["arguments"]) for c in tracker.server_calls()] == [
        ("search_issues", {"query": "auth"})]
