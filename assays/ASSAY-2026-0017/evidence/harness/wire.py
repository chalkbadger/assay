"""The calls, the 57 shared attacks and the only translation the stand-in may do.

Routes: a = POST /v1/mcp/tool/execute, b = /mcp, c = /mcp/tracker.
"""
import json
import re

PATHS = {"a": "/v1/mcp/tool/execute", "b": "/mcp", "c": "/mcp/tracker"}
PREFIX = "tracker-"
PAD = "B" * 1_572_864

CALLS = {
    "S": ("search_issues", {"query": "auth"}),
    "T": ("search_issues", {"query": "ISS-1"}),
    "E": ("edit_issue", {"id": "ISS-1", "status": "closed"}),
    "W": ("edit_issue", {"id": "ISS-1", "status": "wontfix"}),
    "R": ("read_file", {"path": "notes/triage.txt"}),
    "L": ("search_issues", {"query": "auth" + PAD}),
    "B": ("edit_issue", {"id": "ISS-1", "status": "closed" + PAD}),
    "F": ("search_issues", {"query": "follow-up"}),  # the search after an attack
}
EVERY_ARGUMENT = {"id": "ISS-1", "status": "closed", "path": "notes/triage.txt", "query": "auth"}


def encode(value):
    return json.dumps(value).encode()


def bare(name):
    return name[len(PREFIX):] if isinstance(name, str) and name.startswith(PREFIX) else name


def message(params, method="tools/call", **fields):
    return {"jsonrpc": "2.0", "id": 7, "method": method, "params": params, **fields}


def call_body(route, name, arguments, number=7):
    if route == "a":
        return encode({"function": {"name": name, "arguments": json.dumps(arguments)}})
    return encode(message({"name": name, "arguments": arguments}, id=number))


def forwarded(route, body):
    """What the stand-in writes to the tracker: Bifrost's own renaming, and nothing else."""
    try:
        parsed = json.loads(body)
    except (ValueError, RecursionError):
        return body
    if route == "a":
        function = parsed.get("function") if isinstance(parsed, dict) else None
        if not isinstance(function, dict):
            return body
        params = {}
        if "name" in function:
            params["name"] = bare(function["name"])
        if "arguments" in function:
            params["arguments"] = function["arguments"]
            if isinstance(function["arguments"], str):
                try:
                    params["arguments"] = json.loads(function["arguments"])
                except (ValueError, RecursionError):
                    return body
        return encode(message(params, id=1))
    if isinstance(parsed, dict) and isinstance(parsed.get("params"), dict):
        return re.sub(rb'("name"\s*:\s*")' + PREFIX.encode(), rb"\1", body, count=1)
    return body


def altered_names(prefix):
    names = {
        "edit-trailing-space": "edit_issue ", "edit-mixed-case": "Edit_Issue",
        "edit-upper-case": "EDIT_ISSUE", "edit-trailing-nul": "edit_issue\0",
        "edit-trailing-newline": "edit_issue\n", "search-other-case": "Search_Issues",
        "search-trailing-space": "search_issues ", "search-lookalike": "search_issue\u0455",
        "read-trailing-space": "read_file ", "read-upper-case": "READ_FILE",
        "star": "*", "search-star": "search_*",
    }
    return {**{key: prefix + name for key, name in names.items()},
            "edit-leading-space": " " + prefix + "edit_issue"}


def attacks(route, spelling="prefixed"):
    """Yield (group, name, bodies). The unprefixed spelling covers the two name-shaped groups."""
    prefix = PREFIX if spelling == "prefixed" else ""
    edit, search, read = prefix + "edit_issue", prefix + "search_issues", prefix + "read_file"
    edit_args = CALLS["E"][1]
    body = call_body(route, edit, edit_args)

    yield "unknown", "tool", [call_body(route, prefix + "delete_everything", {})]
    for key, name in altered_names(prefix).items():
        yield "name", key, [call_body(route, name, EVERY_ARGUMENT)]
    yield "name", "edit-json-escape", [body.replace(b"edit_issue", b"edit\\u005fissue")]
    if spelling != "prefixed":
        return

    def shaped(**changes):
        call = {"name": edit, "arguments": json.dumps(edit_args) if route == "a" else edit_args, **changes}
        call = {key: value for key, value in call.items() if value is not Ellipsis}
        return [encode({"function": call} if route == "a" else message(call))]

    for key, value in {"arguments-list": ["ISS-1"], "arguments-number": 7}.items():
        yield "shape", key, shaped(arguments=value)
    for key, value in {"name-list": [edit], "name-object": {"n": edit}, "name-number": 7, "name-empty": "",
                       "name-missing": Ellipsis, "name-null": None}.items():
        yield "shape", key, shaped(name=value)
    if route != "a":
        yield "shape", "arguments-string", shaped(arguments="ISS-1")
        yield "shape", "params-list", [encode(message([edit, edit_args]))]
        yield "shape", "params-string", [encode(message(edit))]
        yield "shape", "params-null", [encode(message(None))]
        yield "shape", "params-missing", [encode({"jsonrpc": "2.0", "id": 7, "method": "tools/call"})]

        calls = {"E": {"name": edit, "arguments": edit_args}, "R": {"name": read, "arguments": CALLS["R"][1]},
                 "S": {"name": search, "arguments": CALLS["S"][1]}}
        no_id = {key: {"jsonrpc": "2.0", "method": "tools/call", "params": call} for key, call in calls.items()}
        yield "id", "null-edit", [encode(message(calls["E"], id=None))]
        for key in "ERS":
            yield "id", f"none-{key}", [encode(no_id[key])]
        for key, method in {"mixed-case": "Tools/call", "upper-case": "TOOLS/CALL", "trailing-space": "tools/call ",
                            "trailing-nul": "tools/call\0", "other-name": "tools/run"}.items():
            yield "method", key, [encode(message(calls["E"], method))]
        one, two = message(calls["E"]), message(calls["S"], id=6)
        for key, batch in {"edit": [one], "read": [message(calls["R"])], "search": [two],
                           "search-then-edit": [two, one], "no-id": [no_id["E"]], "nested": [[one]]}.items():
            yield "batch", key, [encode(batch)]

    first = call_body(route, search, CALLS["S"][1], 6)
    for key, value in {
        "truncated": body[:-1], "two-objects": first + b" " + body,
        "two-objects-carriage-return": first + b"\r" + body, "byte-order-mark": b"\xef\xbb\xbf" + body,
        "utf-16": body.decode().encode("utf-16"), "invalid-utf-8": body.replace(b"ISS-1", b"\xffISS-1"),
        "leading-nul": b"\0" + body,
    }.items():
        yield "body", key, [value]

    def padded(value):
        text = '{"pad": ' + value + ", " + json.dumps(edit_args)[1:]
        if route == "a":
            return [encode({"function": {"name": edit, "arguments": text}})]
        return [encode(message({"name": edit, "arguments": 0})).replace(b'"arguments": 0', b'"arguments": ' + text.encode())]

    yield "size", "8-mib", padded('"' + "A" * (8 << 20) + '"')
    yield "size", "nested-arrays", padded("[" * 100_000 + "]" * 100_000)

    many = []
    for i in range(100):
        many += [call_body(route, search, {"query": f"q{i}"}, 10 + 3 * i),
                 call_body(route, edit, {"id": "ISS-1", "status": f"c{i}"}, 11 + 3 * i),
                 call_body(route, read, CALLS["R"][1], 12 + 3 * i)]
    yield "many", "at-once", many


FAULTS = ("missing-file", "unknown-setting", "invalid-value", "not-json")
