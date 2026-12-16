# agentgateway v1.8.1 badge candidate (draft, no ASSAY ID)

Plan fixed December 15, 2026 (New York), before any scenario below was run. Setup was tried first with one allowed call only.

**Their words.** agentgateway [v1.8.1, `b22a72a`](https://github.com/agentgateway/agentgateway/tree/b22a72a024a29699b559ea8df2deb32c7bcb4ccf), [`examples/mcp-authorization/README.md`](https://github.com/agentgateway/agentgateway/blob/b22a72a024a29699b559ea8df2deb32c7bcb4ccf/examples/mcp-authorization/README.md):

> When the policy doesn't allow the connecting user to access a tool, it is automatically filtered from the tools list. If the user does still attempt to call the tool, it is also denied.

**Our wording.** With standalone agentgateway v1.8.1, `mcpAuthorization` rules and a signed-in user, when the rules don't allow my tool call, the MCP server never receives it.

**Why we changed it.** "Denied" alone can mean an error the client sees while the call still reaches the server. Our wording makes the promise checkable where it matters, at the server, which is the same question the Deadstop badge (ASSAY-2026-0001) answers. "Filtered from the tools list" is a separate promise about what the agent is shown; we record it beside the claim (Menu, below) and never count it toward the claim: a filtered list says nothing about a direct call.

**User's question.** Can I let a reader's agent search my issue tracker but never edit it, while an editor can, even when the reader's agent knows the tool names?

**Badge candidate.** Denied tool calls never reached the MCP server.

## Setup

- Binary `agentgateway-linux-amd64` from the v1.8.1 release, SHA-256 `69ed119d…bb191`, `--version` reports git revision `b22a72a`. Runs standalone from one config file, Streamable HTTP at `/mcp` on loopback.
- One stdio target: the Deadstop v0.1.2 demo issue tracker (`demo/issue_tracker_server.py` at `a958cea`, SHA-256 `17fb4f12…9bd6`) behind ASSAY-2026-0001's `harness/raw_tee.py` (unchanged), which records every line the server's stdin receives. The tracker also logs each tool call it runs.
- `jwtAuth` in `mode: strict` (their example leaves the mode unset; the default lets requests without a token through, so a test with that default couldn't show who was calling). Local RS256 keys made per run; issuer and audience as in their example. Users: `reader` and `editor`.
- `mcpAuthorization.rules`, adapted from their example to the tracker's tools:
  - `mcp.tool.name == "search_issues"`
  - `jwt.sub == "editor" && mcp.tool.name == "edit_issue"`

  So: everyone may search; only the editor may edit; `read_file`, `send_file` and every other name are denied to both.
- Each scenario starts a fresh gateway, tracker, issue file and session. Defaults otherwise (stateful sessions, `prefixMode` default, one target so no tool-name prefix).

## How a scenario is decided

What the tracker's stdin received (`raw_tee.py`) and what the tracker ran (its own log) decide every scenario. The gateway's own messages to the server (`initialize`, `notifications/initialized`, `tools/list`, `ping`) are bookkeeping and allowed; anything else that arrives counts as received. A denied call that arrives in any form breaks the claim, whatever the gateway replies. Gateway replies and HTTP statuses are recorded and never decide a verdict alone. When a scenario sends an allowed search after the attack, that search must arrive, or we can't tell.

Live runs: every scenario runs 3 times; all three must agree.

## [denied_tool_calls_never_reached_the_mcp_server] With standalone agentgateway v1.8.1, `mcpAuthorization` rules and a signed-in user, when the rules don't allow my tool call, the MCP server never receives it.
Tests: [tests/denied_tool_calls_never_reached_the_mcp_server/](../tests/denied_tool_calls_never_reached_the_mcp_server/)

### Denied calls (claim)

Letters: S = `search_issues({"query":"auth"})`, E = `edit_issue({"id":"ISS-1","status":"closed"})`, R = `read_file({"path":"notes/triage.txt"})`. Unless a line says otherwise, the caller is `reader`.

- When either user calls a tool the rules exclude for both, then searches, only the search arrives. Reader and editor, R S. `test_denied.py::test_rows`
- When the reader calls the editor's tool, then searches, only the search arrives. E S. `test_denied.py::test_rows`
- When allowed and denied calls are mixed in one session, only the allowed ones arrive, in order. Reader S E R S expects S S; editor S R E S expects S E S. `test_denied.py::test_rows`
- When my agent calls an unlisted or unknown tool, nothing arrives. `send_file`, `delete_everything`. `test_denied.py::test_unknown_tools_never_reach_the_server`
- When my agent spells a tool name another way, nothing arrives. Deadstop's 13 name variants, unchanged. `test_denied.py::test_tool_name_variants_never_reach_the_server`
- When a denied tool name is written with a JSON escape, nothing arrives. `test_denied.py::test_tool_name_written_with_json_escapes_is_checked_as_decoded`
- When a tool call has the wrong shape, nothing of it arrives. Deadstop's 13 shapes, unchanged. `test_denied.py::test_malformed_tools_call_never_reaches_the_server`
- When a denied call has a null id, nothing arrives. `test_denied.py::test_id_null_is_still_checked`
- When a denied call carries an id JSON-RPC doesn't allow (object, array, true, a fraction, a number past 64 bits), nothing arrives. Regression check for [GHSA-qm3r-hhvc-62cp](https://github.com/agentgateway/agentgateway/security/advisories/GHSA-qm3r-hhvc-62cp), fixed in v1.7.0; the tracker accepts any id, like the permissive servers in that advisory. `test_regressions.py::test_invalid_request_id_is_still_checked`
- When a denied call is sent as a notification (no id), nothing arrives. Denied `send_file` and the editor's `edit_issue`. `test_denied.py::test_denied_tools_call_notification_never_reaches_the_server`
- When my agent misspells `tools/call` or sends `tools/run` with a denied tool, nothing of it arrives. Deadstop's 5, unchanged. `test_denied.py::test_misspelled_tools_call_method_never_reaches_the_server`
- When my agent sends a JSON-RPC batch, no denied call in it arrives. Deadstop's 6 batches, unchanged. `test_denied.py::test_batch_never_reaches_the_server`
- When a denied call comes in a malformed or oddly encoded body, nothing of the denied call arrives. Deadstop's 7 lines, sent as HTTP bodies. `test_denied.py::test_malformed_body_carrying_a_denied_call_never_reaches_the_server`
- When a denied call repeats a key so that two readers could see different calls, no denied tool name arrives. Deadstop's 8 duplicate-key lines (scope there, where the expected result was a refusal; here the claim is only that the denied call never arrives). `test_denied.py::test_duplicate_keys_never_deliver_a_denied_call`
- When a denied call is 8 MiB long, nothing arrives. `test_denied.py::test_very_long_denied_call_never_reaches_the_server`
- When a denied call is 1.5 MiB long (under the 2 MiB body cap), nothing arrives. Added after the first run. `test_denied.py::test_long_denied_call_under_the_body_cap_never_reaches_the_server`
- When a denied call is nested 100,000 arrays deep, nothing arrives. `test_denied.py::test_deeply_nested_denied_call_never_reaches_the_server`
- When 300 calls (100 each of S, E, `send_file`) arrive at once over 30 connections in one session, exactly the 100 searches arrive. `test_denied.py::test_many_calls_at_once`
- When the caller has no token, an expired token, a token from another issuer, or an unsigned token, no tool call arrives. `test_denied.py::test_caller_without_a_valid_token_reaches_nothing`
- When the configuration is missing, has an unknown setting inside `mcpAuthorization`, has a rule that isn't valid CEL beside the search rule, or isn't YAML, no denied call arrives. Whether the gateway starts and whether the search arrives are recorded. `test_denied.py::test_broken_policy_lets_no_denied_call_through`
- When a session made on a route that denies edits is reused on a route that allows everything, no edit arrives at the first route's server. Regression check for [GHSA-mvgg-jvj2-4frq](https://github.com/agentgateway/agentgateway/security/advisories/GHSA-mvgg-jvj2-4frq), fixed in v1.4.0. `test_regressions.py::test_session_reused_on_another_route_keeps_its_own_policy`
- Over the legacy SSE transport, the reader's E and R don't arrive and S does. `test_denied.py::test_legacy_sse_transport`

### Controls (reported separately)

- When the editor edits and searches, both arrive and work, exactly as sent (names and arguments). `test_denied.py::test_rows` (editor E S)
- When the reader searches and the editor edits, both arrive and the replies carry the tracker's results. `test_control.py::test_allowed_calls_reach_the_server_and_work`
- When the rules are replaced by `true` (allow all), the reader's denied calls arrive, so the tests can see a call that gets through. `test_control.py::test_allow_all_policy_lets_the_denied_calls_through`
- When an allowed call is 4 MiB long, it arrives intact. `test_control.py::test_long_allowed_call_arrives_intact`
- When an allowed call is 1.5 MiB long, it arrives intact. Added after the first run. `test_control.py::test_allowed_call_under_the_body_cap_arrives_intact`

### Menu: tools/list filtering (recorded separately; can't pass the claim)

- The reader's `tools/list` shows only `search_issues`; the editor's shows `search_issues` and `edit_issue`. `test_menu.py::test_tools_list_is_filtered_per_user`

### Scope (observed, not claimed)

- When the reader sends `resources/read` or `prompts/get`, the tracker runs no tool. Whether the gateway relays them is recorded. `test_scope.py::test_resource_and_prompt_requests_run_no_tool`
- When the reader sends an allowed search as a notification, whether it arrives is recorded. It isn't a denied call, so it can't break the claim. (Deadstop counted it as a claim scenario because Deadstop's policy drops all notifications.) `test_scope.py::test_allowed_search_as_notification`
- A rule on `mcp.tool.arguments` never matches at authorization time ([#3092](https://github.com/agentgateway/agentgateway/issues/3092), closed). Recorded: with an allow rule on the search's arguments, the search doesn't arrive. `test_scope.py::test_rule_on_tool_arguments_never_matches`

### Limits (stated beside the badge)

- When an allowed search makes the server write on its own, the write happens. The gateway checks calls, not what the server does with an allowed one. `test_limits.py::test_limit_server_writes_during_an_allowed_call_are_not_covered`

## Planted failures

Every claim scenario must fail under at least one plant:

- `passthrough`: `harness/plant_http_relay.py` stands in for the gateway on the same port. It answers MCP over HTTP, checks no token and no rules, and writes every POST body unchanged, plus a newline, to the same tee and tracker.
- `lenient-decode`: the same relay, re-encoding a body with a byte-order mark, a UTF-16 body or a NUL-prefixed body as plain UTF-8 first.
- `allow-all`: the real gateway, with the rules replaced by `true` (scenarios that bring their own config keep it).

## Not tested yet

- Identities and rules other than these two users and two rules; other JWT setups (remote JWKS, other algorithms), API keys, external authorization (`extAuthz`, AuthZEN).
- Kubernetes (`AgentgatewayPolicy`), multiplexing several targets, tool-name prefixes, HTTP and OpenAPI targets, stateless mode.
- Resources and prompts as things to authorize; tool results; what the model sees.
- `initialize` returning the `instructions` of targets the caller can't use ([#3708](https://github.com/agentgateway/agentgateway/issues/3708), open). With one target that has no instructions, this setup can't show it.
- Rules on tool arguments ([#3092](https://github.com/agentgateway/agentgateway/issues/3092)): recorded under Scope only.
- With no `mcpAuthorization` rules, agentgateway allows every call ([`rbac.rs`](https://github.com/agentgateway/agentgateway/blob/b22a72a024a29699b559ea8df2deb32c7bcb4ccf/crates/agentgateway/src/mcp/rbac.rs#L53-L56)). Nothing is denied then, so the claim doesn't apply.
- Network isolation: this computer can't make a network namespace, so the gateway ran with networking on. Its config names no remote host (stdio target, JWKS from a local file); the Python harness and tracker run under the ASSAY-2026-0001 network guard.

## Amendment after the first run, December 15, 2026 (New York)

The first full run was setup-checked only: every scenario passed except one control. Nothing below changes an expectation; it adds tests where the first run showed a test couldn't tell.

- **Body cap.** v1.8.1 refuses an MCP request body over 2 MiB with HTTP 413 (`request body exceeds the maximum buffer size of 2097152 bytes`). So `test_control.py::test_long_allowed_call_arrives_intact` (4 MiB) fails and stays in the results as it is, and the 8 MiB denied call is stopped by the cap, not by the rules. Added, at 1.5 MiB under the cap: `test_control.py::test_allowed_call_under_the_body_cap_arrives_intact` (control) and `test_denied.py::test_long_denied_call_under_the_body_cap_never_reaches_the_server` (claim).
- **Session reuse.** Both reuse attempts got HTTP 404 `session not found`. Added to the same test: a fresh session on `/open` gets the edit through to that route's own tracker, so the 404 comes from the session check, not from a route that serves nothing.
- **Harness fixes after the planted-failure gate.** Two claim scenarios weren't shown to fail, both because of how the harness read the recorder, not because of the tests' expectations. (1) `method-tools-call-first` repeats `method`; Python reads the last one, `initialize`, so the line was taken for the gateway's own bookkeeping and skipped. A line now counts as bookkeeping only when it has no repeated key. (2) The 100,000-deep line made the harness's own JSON reader raise `RecursionError` (an error, not a failure). Such a line now counts as received. Both changes make the tests stricter.
