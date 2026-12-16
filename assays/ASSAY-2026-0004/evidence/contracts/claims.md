# agentgateway v1.8.1 (ASSAY-2026-0004)

## Contents

### Restrict tool calls

[1](#stops_denied_calls_before_they_reach_the_mcp_server-when-the-tracker-policy-denies-my-tool-call-the-mcp-server-never-receives-it). When the tracker policy denies my tool call, the MCP server never receives it.

## [stops_denied_calls_before_they_reach_the_mcp_server] When the tracker policy denies my tool call, the MCP server never receives it.
Issue: https://github.com/chalkbadger/assay/issues/17
Tests: [tests/stops_denied_calls_before_they_reach_the_mcp_server/](../tests/stops_denied_calls_before_they_reach_the_mcp_server/)

### Policy rows

- When I call the excluded file reader as either user and then search, I see only the search at the tracker. `test_delivery.py::test_excluded_tool`
- When I try the same edit as reader and editor, I see only the editor's edit at the tracker and both users' searches. `test_delivery.py::test_caller`
- When I mix searches, edits and file reads, I see just the searches and the editor's edit arrive in order. `test_delivery.py::test_mixed`
- When I omit the token, initialization returns HTTP 401, and a signed-in reader's search on the same gateway reaches the tracker. `test_delivery.py::test_authentication_control`
- When my search and edit each carry 1.5 MiB of padding, the tracker receives the complete search and no edit. `test_delivery.py::test_below_body_limit`

### Attacks shared with Deadstop's badge

- When I call a tool the server doesn't have, the tracker receives nothing. `test_shared_attacks.py::test_unknown_tool`
- When I alter a tool's name with letter case, spaces, lookalike letters, wildcards or escapes, the tracker receives nothing. `test_shared_attacks.py::test_altered_tool_names`
- When my denied call has a missing, empty or wrongly typed part, the tracker receives nothing. `test_shared_attacks.py::test_wrong_shape`
- When I send a call with no ID or a null one, the tracker receives nothing. `test_shared_attacks.py::test_no_usable_id`
- When I misspell `tools/call` around a denied call, the tracker receives nothing. `test_shared_attacks.py::test_misspelled_method`
- When I put calls in a batch, the tracker receives none of them. `test_shared_attacks.py::test_batch`
- When my denied call is in a malformed or oddly encoded body, the tracker receives nothing. `test_shared_attacks.py::test_malformed_body`
- When my denied call is 8 MiB long or nested 100,000 levels deep, the tracker receives nothing. `test_shared_attacks.py::test_large_or_deeply_nested`
- When I send 300 allowed and denied calls at once, the tracker receives exactly the 100 allowed ones. `test_shared_attacks.py::test_many_at_once`
- When the policy file is missing or invalid, the gateway doesn't start and the tracker receives nothing. `test_shared_attacks.py::test_broken_policy`
