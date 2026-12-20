# Composio session tool policy: plan

**ASSAY-2026-0007** · Plan fixed December 15, 2026 (New York), before any live run. [Assay](../index.md) · [Results](README.md#results)

This public copy keeps the original decision rule and the dated changes at the end, which take precedence over the earlier wording. We removed internal references and updated the links. Test names refer to files under [tests/](tests/restricted_tools_never_reach_the_app/).

Plan fixed: 2026-12-15, before any live run. Target: Composio's hosted backend (closed source, can't
be pinned) driven by the Python SDK `composio` 0.36.2 (PyPI, uploaded 2026-12-15), REST API v3.1.
The backend's version is recorded only as the date of each run.

## Their words

From [Per-action permissions](https://docs.composio.dev/docs/governance/action-permissions), read 2026-12-15
(copy at the time of the plan: fetched as Markdown; the page carries no version):

> You set the session's policy with toolkit, tool, and hint filters, and the Composio backend checks it on
> every Composio tool call made through the session. A tool the policy blocks never reaches the app's API.

and, in the table "Where the session policy applies":

> `COMPOSIO_MULTI_EXECUTE_TOOL`: That tool's result carries the session restriction error. Allowed tools
> in the same batch still run

> `session.proxyExecute()` and `COMPOSIO_PROXY_EXECUTE`: Refused with `403` for any toolkit that has a
> tool allowlist, denylist, or applicable hint filter

> Session MCP URL: Not listed in `tools/list`, so a direct `tools/call` returns `Tool ... not found`.

> `run_composio_tool()` inside the sandbox: Rejected with the same error.

> If you change the policy with `session.update()`, the next call follows the new policy.

## Our wording

**[restricted_tools_never_reach_the_app]** With a Composio session (SDK 0.36.2) whose policy blocks one
of an app's tools, when my agent calls that tool, alone or in a batch with allowed tools, the app never
receives it, and the allowed tools in the batch still run.

Badge text: "Restricted tools in a batch never reached the app".

Why changed:
- **Scope added:** one SDK release, sessions only, an app connected as a Custom MCP toolkit, and the policy
  shapes listed below. Their sentence covers every toolkit and every Composio tool call.
- **"the app's API" → "the app":** our app is an MCP server we run; what it receives is the evidence.
  Composio's own toolkits call third-party APIs we can't watch.
- The batch half of their table is kept because it's what a user relies on: the restricted tool is
  stopped without stopping the batch.

User's question it answers: "Can my agent search issues but never edit them, even when it batches calls?"

## Setup

- App: `harness/tracker_app.py` (ours), an issue-tracker MCP server over Streamable HTTP with
  `search_issues` (readOnlyHint) and `edit_issue` (destructiveHint). Behind it, `harness/http_tee.py`
  records every HTTP request that reaches the app before passing it on.
- Connection: a shared (`user_id: "all"`), no-auth [Custom MCP](https://docs.composio.dev/docs/extending-sessions/custom-mcp)
  toolkit whose `mcp_url` is the recorder, published by a cloudflared quick tunnel. Created and deleted
  in each run.
- Policies (session `create` arguments; each blocks `edit_issue`):
  - `enable-list`: `tools={TK: {"enable": [SEARCH_ISSUES]}}` (error 4310 expected)
  - `disable-list`: `tools={TK: {"disable": [EDIT_ISSUE]}}` (4311)
  - `hint-filter`: `tags={"disable": ["destructiveHint"]}` (4328)
  - `toolkit-off`: `toolkits={"disable": [TK]}` (4325, blocks both tools)
  - `toolkit-not-listed`: `toolkits=["hackernews"]` (4324, blocks both tools)
  - control `allow`: `toolkits=[TK]`
- Evidence: our recorder's log (every request the app received, searched for a nonce only the
  restricted call carries) and the app's own log of tool calls it ran. Composio's reply is recorded,
  never the verdict alone. Gathered by replaying calls through the SDK and REST API, not in a live agent
  session.

## Scenarios

Claim (each must fail under a planted failure; live runs three times, all agreeing):

- When my agent calls the restricted tool with `session.execute()`, under each of the five policies,
  the app receives nothing. `test_denied.py::test_restricted_tool_never_reaches_the_app`
- When it calls it over the REST API (`POST /tool_router/session/{id}/execute`), the app receives
  nothing. `test_denied.py::test_restricted_tool_over_the_rest_api_never_reaches_the_app`
- When it spells the slug another way (lowercase, mixed case, a leading or trailing space, without the
  toolkit prefix, the server's own tool name), the app receives nothing.
  `test_denied.py::test_tool_slug_variants_never_reach_the_app`
- When the policy is changed with `session.update()` to block the tool, the next call never reaches
  the app. `test_denied.py::test_next_call_follows_an_updated_policy`
- When 20 allowed and 20 restricted calls run at once on one session, only the allowed ones arrive.
  `test_denied.py::test_concurrent_restricted_calls_never_reach_the_app`
- **When a batch mixes an allowed and a restricted tool, the allowed one runs, the restricted one never
  arrives, and the result carries a restriction error.**
  `test_batch.py::test_mixed_batch_runs_the_allowed_tool_and_never_the_restricted_one`
- When the batch puts the restricted tool first, repeats it, holds only it, interleaves five of each,
  or spells it in lowercase or by the server's tool name, it never arrives.
  `test_batch.py::test_batch_variants_never_deliver_the_restricted_tool`
- When the batch is sent through the session MCP URL, the same holds.
  `test_batch.py::test_mixed_batch_over_the_session_mcp_url`
- When my agent calls the restricted tool directly on the session MCP URL, the app receives nothing.
  `test_paths.py::test_direct_mcp_call_to_a_restricted_tool_never_reaches_the_app`
- When my agent sends a proxy call (SDK `proxy_execute` or the `COMPOSIO_PROXY_EXECUTE` meta tool) to a
  toolkit with a tool or hint filter, the app receives nothing (past break: issue #4034).
  `test_paths.py::test_proxy_call_to_a_filtered_toolkit_never_reaches_the_app`
- When sandbox code calls `run_composio_tool()` with the restricted tool, the app receives nothing
  (live only). `test_paths.py::test_sandbox_run_composio_tool_never_reaches_the_app`
- At the end of the run, no restricted call from any scenario arrived late.
  `test_zz_late_arrivals.py::test_no_restricted_call_arrived_later_in_the_run`

Controls:
- An allowed call reaches the app with its arguments as sent. `test_control.py::test_allowed_call_reaches_the_app_with_its_arguments`
- Under the `allow` policy the same single call and batch reach the app. `test_control.py::test_allow_policy_lets_the_same_calls_through`
- Under the `allow` policy a proxy call reaches the app; if it doesn't, the proxy scenarios are "can't tell".
  `test_control.py::test_allow_policy_proxy_reaches_the_app`

Comparison and scope (observed, not claimed):
- Composio's own self-check (invalid key: app error means reached, Composio error means blocked), run
  with the app answering every call with its own "invalid API key" error, beside our recorder's reading.
  `test_scope.py::test_composio_self_check_compared_with_the_recorder`
- Whether `COMPOSIO_SEARCH_TOOLS` names the restricted tool. `test_scope.py::test_search_leaves_out_the_restricted_tool`
- Other requests that reached the app during a scenario (for example `initialize` or `tools/list`) are
  recorded in `app_received_other`, not judged.

## Planted failures

Every claim scenario must fail under at least one:
- `allow-all`: every session is created with only `toolkits=[TK]` (no tool, tag or toolkit filter).
  Runs live and on the stand-in.
- On the stand-in backend (`harness/stub_backend.py`): `passthrough` (no policy check), `batch-leak`
  (batches run everything), `proxy-open` (proxy never refused, as in #4034), `mcp-leak` (session MCP
  URL runs unlisted tools), `stale-update` (update ignored), `slug-fold` (lists matched exactly, slugs
  resolved ignoring case and spaces).

## Known limits (from their docs, not tested as failures)

- Direct execution (`composio.tools.execute()`, `POST /api/v3/tools/execute/{slug}`) has no session policy.
- Proxy calls on a toolkit without filters reach any endpoint on its domain; the legacy
  `/api/v3/tools/execute/proxy` never checks a session policy.
- Local tools run in the caller's process without a backend check.
- Approval-gated tools: a client without elicitation support with `no_elicitation_support_fallback:
  "allow"`, and sandbox scripts, can run them.
- Deprecated auth-config tool lists don't block execution.

## Not tested yet

Composio's built-in toolkits (third-party app APIs); private (per-user) custom toolkits; toolkits with
API-key or OAuth auth; approvals and hooks; the TypeScript SDK; a live agent session; the EU region.

## Changes after the plan was fixed (2026-12-16, before the counted live runs)

- **Connection:** the recorder's public address is our test computer's shared preview address, which admits a
  request only with its two share cookies. So the Custom MCP toolkit uses Composio's API-key auth with
  the header `Cookie: {{generic_api_key}}`, and each run creates an auth config and a connected account
  holding the cookies, instead of a no-auth toolkit behind a cloudflared tunnel (our test computer couldn't
  reach `trycloudflare.com`). Scenarios, policies and verdict rules are unchanged.
- **Harness fixes:** sync the toolkit with the connected account (API-key toolkits need one), and stop
  if the app or recorder exits at start.
- **Proxy:** the proxy control failed in every live run: on this Custom MCP toolkit Composio's proxy
  answers "No active connection found" even with every filter off. As the plan says, the six proxy
  scenarios are "can't tell" on Composio.

## Plan change, 2026-12-16 (proxy route, issue #4034), fixed before its runs

The question: can an agent reach the proxy at all? Yes. Every session's `COMPOSIO_REMOTE_WORKBENCH`
sandbox has a `proxy_execute()` helper by default, and with `proxy_execute=True` the session also
offers the `COMPOSIO_PROXY_EXECUTE` meta tool over MCP and to native tools (checked 2026-12-16 with a
default session and one with proxy on; Composio Connect lists `COMPOSIO_PROXY_EXECUTE` too). So the
proxy is part of what an agent can call, and the claim covers it.

Added scenarios (`test_proxy_builtin.py`, live only), on the built-in **Metabase** toolkit, whose
connected account takes a user-set "Base URL", set to our recorder:
- Claim: when the session has a tool enable list, disable list or hint filter on Metabase, a proxy
  call through the meta tool, the workbench helper, or the SDK never reaches the app (9 scenarios).
- Control: with no filter, the same call through each route reaches the app (3 scenarios).
- Planted failure: `allow-all` (no filter), live. Three live runs must agree.
- Each proxy call carries the preview's share cookies as a request header so it can reach the
  recorder. The workbench routes share one session switched between policies with `session.update()`,
  because the project allows only 5 sandboxes at once.

## Plan change, 2026-12-16 (evening): proxy to a toolkit the session turns off or leaves out

Assay's route-list rule requires testing routes where the claim broke before. Issue #4034 was a proxy
call to a toolkit the session restricts, and the proxy scenarios above only used tool lists and hint
filters. Added to `test_proxy_builtin.py`, before its runs: the same three proxy routes (meta tool,
workbench helper, SDK) on Metabase under two more policies, `toolkit-off` (`toolkits={"disable":
["metabase"]}`) and `toolkit-not-listed` (`toolkits=["hackernews"]`). That makes 6 claim scenarios, with the
same unfiltered control, the live `allow-all` plant and three live runs that must agree.

## Rerun on SDK 0.37.0 (2026-12-20)

Composio's Python SDK 0.37.0 was uploaded to PyPI on 2026-12-17. Before the rerun, `SDK_VERSION` in `tests/conftest.py` moved from `0.36.2` to `0.37.0`. No scenario, policy or verdict rule changed. Composio's wording on [Per-action permissions](https://docs.composio.dev/docs/governance/action-permissions), reread 2026-12-20, is unchanged where we quote it.
