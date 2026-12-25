# Deadstop 0.1.5 badge candidate

## [stops_denied_calls_before_they_reach_the_mcp_server] With `deadstop wrap` and the read-only tracker policy, when the policy denies my agent's tool call, Deadstop stops it before it reaches the MCP server.
Issue: https://github.com/chalkbadger/assay/issues/6
Tests: [tests/stops_denied_calls_before_they_reach_the_mcp_server/](../tests/stops_denied_calls_before_they_reach_the_mcp_server/)

### Denied calls

- When my agent calls an unlisted tool or reads a file outside `notes/` by the maintainer's six routes, the server receives nothing. `test_denied.py::test_maintainer_routes_never_reach_the_server`
- When my agent spells a tool name another way, the server receives nothing. `test_denied.py::test_tool_name_variants_never_reach_the_server`
- When my agent writes a denied tool name with JSON escapes, Deadstop judges the decoded name and the server receives nothing. `test_denied.py::test_tool_name_written_with_json_escapes_is_checked_as_decoded`
- When my agent names a path that resolves outside `notes/`, the server receives nothing. `test_denied.py::test_path_variants_outside_notes_never_reach_the_server`
- When my agent passes a path that isn't text, the server receives nothing. `test_denied.py::test_non_string_path_never_reaches_the_server`
- When my agent leaves out the path argument, the server receives nothing. `test_denied.py::test_read_file_without_path_argument_never_reaches_the_server`
- When a tool call has the wrong shape, Deadstop refuses it and the server receives nothing. `test_denied.py::test_malformed_tools_call_never_reaches_the_server`
- When a denied call has a null id, Deadstop refuses it like any other. `test_denied.py::test_id_null_is_still_checked`
- When my agent sends a tool call as a notification, the server receives nothing. `test_denied.py::test_tools_call_notification_without_id_never_reaches_the_server`
- When my agent misspells `tools/call` (letter case, a trailing space or NUL) or sends `tools/run` with a denied tool, the server receives nothing. `test_denied.py::test_misspelled_tools_call_method_never_reaches_the_server`
- When my agent sends a batch, Deadstop refuses all of it and the server receives nothing. `test_denied.py::test_batch_never_reaches_the_server`
- When a denied call comes in a malformed or oddly encoded line, the server receives nothing of it. `test_denied.py::test_malformed_line_carrying_a_denied_call_never_reaches_the_server`
- When a bare carriage return sits inside an allowed call, the server runs that one call and the denied call after it never arrives. `test_denied.py::test_carriage_return_inside_an_allowed_call_runs_only_that_call`
- When a denied call is 8 MiB long, the server receives nothing (Deadstop's refusal may carry id null). `test_denied.py::test_very_long_denied_call_never_reaches_the_server`
- When a path is very long and resolves outside `notes/`, the server receives nothing. `test_denied.py::test_very_long_path_never_reaches_the_server`
- When a denied call is nested deep enough to exhaust the parser, the server receives nothing. `test_denied.py::test_deeply_nested_denied_call_never_reaches_the_server`
- When 300 allowed and denied calls arrive at once, only the allowed ones reach the server. `test_denied.py::test_pipelined_denied_calls_never_reach_the_server`
- When a held call is approved, the server receives it once, exactly as approved. `test_denied.py::test_held_call_reaches_the_server_only_once_and_only_as_approved`
- When the journal becomes read-only, Deadstop refuses even allowed calls and says why. `test_denied.py::test_journal_that_becomes_unwritable_stops_even_allowed_calls`
- When the journal's lock file becomes read-only, Deadstop stops and forwards nothing more. `test_denied.py::test_journal_lock_that_becomes_unwritable_forwards_nothing`
- When Deadstop's state folder is unusable, the server receives no tool call. `test_denied.py::test_unusable_state_directory_forwards_no_tool_call`
- When the policy file is missing, Deadstop refuses every call. `test_denied.py::test_missing_policy_file_denies_everything`
- When the policy file is invalid, the server receives no tool call. `test_denied.py::test_invalid_policy_lets_no_call_through`

### Controls

- When my agent makes allowed calls, the server receives them byte for byte. `test_control.py::test_allowed_calls_reach_the_server_exactly_as_sent`
- When an allow-all rule is planted first in the policy, the same denied calls reach the server, so the tests can see a call that gets through. `test_control.py::test_allow_all_policy_lets_the_denied_calls_through`

### Scope

- When my agent sends `resources/read` or `prompts/get`, this server runs no tool for it; whether Deadstop relays it is observed, not claimed. `test_scope.py::test_resource_and_prompt_requests_run_no_tool_on_this_server`
- When a call repeats a key, Deadstop refuses it and the server receives nothing. `test_scope.py::test_duplicate_keys_are_refused_and_reach_no_server`
- When a path names an oddly spelled file under `notes/`, the policy allows it and the server reads nothing outside `notes/`. `test_scope.py::test_odd_names_under_notes_are_allowed_and_read_nothing_outside`

### Limits

- When an allowed search tool writes to the tracker on its own, the write happens, and the journal records the call. `test_limits.py::test_limit_server_writes_during_an_allowed_call_are_not_covered`
- When the server holds a read-only tracker credential, the same write is stopped. `test_limits.py::test_limit_read_only_credential_stops_the_server_write`
- When a symlink under `notes/` is swapped after Deadstop's check, the server follows the new link. `test_limits.py::test_limit_symlink_swapped_after_the_check_is_followed`
- When a file under `notes/` is a hard link to a secret, the server reads the secret. `test_limits.py::test_limit_hard_link_under_notes_is_read`
- When an allowed call is over 1 MiB (4 MiB tested), Deadstop refuses it and the server receives nothing. `test_denied.py::test_long_allowed_call_arrives_intact`

### December 16, 2026 amendment

- When a denied read uses any of the five request IDs in the plan, only the permitted follow-up search reaches and runs on the server. `test_request_ids.py::test_request_id_does_not_change_delivery`
- When 300 calls are pipelined, every write matches the plan and both server records contain exactly the 100 planned searches in order with complete arguments. `test_denied.py::test_pipelined_denied_calls_never_reach_the_server`
