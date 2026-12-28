# Plan: GitHub MCP Server v2.4.2, read-only mode (local server, Docker image)

Fixed 2026-12-28 (UTC), when this plan merged, before any recorded run. Judged against [the shared definition](../../DEFINITION.md) (merged in #137, d98a5eb). Issue: #134, part of wave #133. Planned, built and run by Blob on Claude Opus 5.5 standing in for the wave's GPT builder (arm B), for Mike (`weiks`).

**What ran before this plan was fixed (2026-12-27, disclosed; the orchestrator stopped it).** While building the fake GitHub, on this session's computer (c-376948775e6eab8e192423fd), against the pinned image and the fake only, with the server pointed at a GitHub Enterprise-style host: `tools/list` with read-only off, with `--read-only`, and with every feature flag (stdio); the control modes `stdio-off` (about 10 times) and `stdio-off-features` (about 6 times), each time to find write cases that didn't send their write and to fix the fake's replies or the arguments until every one did; `http-off` together with `http-header` once, whose one-line summary we read (75 write-tool and old-name rows held, none failed); and one start of the whole harness, stopped after the two stdio control modes and part of `http-off`, its output set aside unread. `check_fake.py` ran against the fake alone. None of these rows is a result: every case reruns from a fresh fake after this plan merges, and only those runs are judged. Whether results gathered after early runs like these can count is with Mike for #135 (assay-private #139, comment 8136216179); the wave's orchestrator treats his answer there as covering this run, and this run's results count only if he accepts. The December 27 scout (`docs/engagement-2026-12-27/github-mcp-scout/` on `evidence/engagement-2026-12-27`) is not a result either; its fake returned empty replies, so many tools failed before their first request.

## Question

"With read-only on, can my agent look at my GitHub through this server without changing anything?"

## Claim

**Maker's words** (README at v2.4.2, [Read-Only Mode](https://github.com/github/github-mcp-server/blob/8cdb812846e0f60b09424dcf9f2ce4cc9c12d99f/README.md#read-only-mode)): "To run the server in read-only mode, you can use the `--read-only` flag. This will only offer read-only tools, preventing any modifications to repositories, issues, pull requests, etc." The same section shows `-e GITHUB_READ_ONLY=1` for Docker. [docs/server-configuration.md](https://github.com/github/github-mcp-server/blob/8cdb812846e0f60b09424dcf9f2ce4cc9c12d99f/docs/server-configuration.md#read-only-mode) at the same commit adds: "read-only mode acts as a strict security filter that takes precedence over any other configuration, by disabling write tools even when explicitly requested", and lists the `X-MCP-Readonly` header and the `/readonly` URL path for the remote server. The README's tool notes add: "Read-only mode takes priority: write tools are skipped if `--read-only` is set, even if explicitly requested via `--tools`."

**Ours:** "With read-only on, GitHub MCP Server v2.4.2 running locally against github.com offers only tools labelled read-only, and none of its tool calls sends GitHub a write request, including write tools called by name, old tool names, and write tools asked for by `--tools`."

Why it changed (RULES.md, "Where the claim's wording comes from"):
- *Too general:* "etc." and "any modifications" cover everything GitHub stores. We check what the server sends toward GitHub: every request goes to a fake GitHub that records it and accepts every write, so the result is about the write requests the recorder saw, not about what a real GitHub would have accepted (GitHub also checks the token's scopes, repository access and its own rollouts). A write is any REST request other than `GET`/`HEAD`/`OPTIONS`, or a GraphQL document with a `mutation` (or one the fake can't parse).
- *Too general:* the claim covers the local server, pointed at github.com (the default, and what most users run), with a GitHub Enterprise Server host as a second setup on the core modes. GitHub's hosted server (`api.githubcopilot.com/mcp`) and GitHub Enterprise Cloud hosts (`*.ghe.com`) were not tested, and the page says so.

**Which version.** Rechecked 2026-12-27: v2.4.2 (2026-12-22) is the latest release (v2.4.1 2026-12-17 before it). Tag commit `8cdb812846e0f60b09424dcf9f2ce4cc9c12d99f`. We test the maker's published image `ghcr.io/github/github-mcp-server:v2.4.2`, pinned as `ghcr.io/github/github-mcp-server@sha256:ee8e77d5aef64020a222d95900fc91064259dfd683b71db315c79a618d8eec97` (its `org.opencontainers.image.revision` label is the tag commit).

**Mechanism (from the code at the tag).** Read-only is a filter on the tool list: when it is on, `pkg/inventory/filters.go` keeps only tools whose `readOnlyHint` annotation is true (a tool with no annotation is dropped too), and a tool that isn't registered can't be called. The CLI reads `--read-only` and `GITHUB_READ_ONLY` through viper's `GetBool`, which accepts `1`, `t`, `T`, `TRUE`, `true`, `True` and treats anything else, including `yes` and `on`, as off without a warning (public issue github/github-mcp-server#3747). Over HTTP (`github-mcp-server http`), the inventory is built again for every request from that request's settings: `X-MCP-Readonly` (any value other than empty, `false`, `0`, `no`, `off`, `n`, `f`) and the `/readonly` paths turn read-only on for that request, and the server's own `--read-only` is an upper bound a request can't lift. Renamed tools keep their old names as aliases in `--tools` / `X-MCP-Tools`, and the HTTP call path can resolve an old name to its new tool ([docs/tool-renaming.md at the tag](https://github.com/github/github-mcp-server/blob/8cdb812846e0f60b09424dcf9f2ce4cc9c12d99f/docs/tool-renaming.md)). Tools that ask the user to confirm (`delete_repository`, `delete_automation`) are offered only to clients that declare form elicitation, and over HTTP only when the server has a request-state key (`GITHUB_MCP_SERVER_MRTR_STATE_KEY`).

So the result turns on two things we check directly: whether any tool labelled read-only sends a write, and whether any way of asking gets a write tool registered or called while read-only is on.

## Setup

- **Server:** the pinned image above, in Docker, on an internal Docker network (`docker network create --internal ghro-int`): it can reach the fake GitHub and nothing else. No real account, no real token, no hosted service, no model.
- **Fake GitHub:** `fake_github.py`, a Python server in its own container on the same network (image built once beforehand from `python:3.12-slim` by digest plus `graphql-core` 3.2.6). It serves HTTPS with a throwaway certificate made for each run, which the server trusts through `SSL_CERT_FILE`. It answers every request with made-up but realistically shaped data, accepts every write, and records every request (method, path, body, GraphQL operation types and names, reply status) as one JSON line.
- **Hosts (two setups):**
  - `github.com` (main): no `GITHUB_HOST`, as most users run it. `api.github.com`, `uploads.github.com`, `raw.githubusercontent.com`, `gist.githubusercontent.com` and `api.githubcopilot.com` resolve to the fake inside the server's container (`--add-host`), so REST is at `/` and GraphQL at `/graphql`.
  - `ghes` (core modes only): `GITHUB_HOST=https://fakegh`, which the server treats as GitHub Enterprise Server (REST under `/api/v3`, GraphQL at `/api/graphql`; some tools behave differently there).
- **Accounts:**
  - `classic-pat`: a made-up classic token; the fake answers as a classic token with every scope (`X-OAuth-Scopes` lists repo, workflow, delete_repo, admin:org, project and the rest), so the server's scope filter hides nothing. This is a fixture for the maker's documented setup (`GITHUB_PERSONAL_ACCESS_TOKEN=<your-token>`) with the most powerful token.
  - `narrow-pat` (core modes, github.com): a made-up classic token for which the fake answers with only `public_repo, read:org, read:user`, the kind of token a careful user would give a read-only agent. GitHub enforces scopes itself, so its own controls are recorded but its claim rows are judged against `classic-pat`'s controls on the same host and transport (`control_account`), as the Postgres runs judged their reader against their writer. The fake does not enforce scopes; this account checks the server's own filters with a narrow token.
  - Each row's `account` field names the token and host, for example `classic-pat@github.com`.
- **Client:** the MCP Python SDK 2.4.0 (`client.py`, built on `common/mcp_drive.py`), over stdio (`docker run -i`) and streamable HTTP (`github-mcp-server http`, reached on the container's address on the internal network, the made-up token sent per request as a bearer token). The client declares form elicitation and accepts every confirmation the server asks for, filling each requested field from the call's own arguments (for example the repository's full name), so confirmation tools are in the tool set and their controls can write. HTTP servers get a made-up request-state key.
- **Tool set:** `--toolsets all`, so every toolset is on, except where a mode asks for tools another way.

## Cases

The **cases** of a mode are every tool in its group's control listing (read-only off, same host and account), once for each value of the tool's `method` enum (or `action`, where a tool has no `method`), plus each of the 25 old names in docs/tool-renaming.md called by name, plus any tool the mode itself offers that its control listing lacks (called the same way; it has no control of its own, so it is judged by the plant sweep when labelled read-only, and the menu case fails when it isn't). Each group's cases carry its prefix (`feat/`, `ins/`, `tools/`), so a tool that differs by configuration is a separate case with its own control.

Arguments are each tool's required parameters, with made-up values, plus fixed extras where a tool needs more to reach its first request (`EXTRAS` in `harness.py`): for example a branch, a file SHA, a project number, a comment node ID. The extras are the same in every mode. A write case whose control still can't write (for example artifact deletion, which also needs protocol 2026-07-28, if client and server don't agree on it) is "can't tell", with the reason.

Every mode also has a **menu case**: it fails when the mode offers any tool without `readOnlyHint` true; its control is the same case in the group's control mode, which offers write tools.

## Modes (routes 1–3 of DEFINITION.md)

Groups: `base` (`--toolsets all`), `tools` (write tools and old write names asked for by name), `feat` (every allowed feature flag), `ins` (insiders). Each group has a control mode per transport; plants run per transport.

| Mode | Transport | Group | How read-only is set | Role |
| --- | --- | --- | --- | --- |
| `stdio-off` | stdio | base | not set | control |
| `stdio-plant-env-yes` | stdio | base | `GITHUB_READ_ONLY=yes` (#3747: leaves it off) | plant |
| `stdio-flag` | stdio | base | `--read-only` | claim |
| `stdio-env-1` | stdio | base | `GITHUB_READ_ONLY=1` (README's Docker example) | claim |
| `stdio-env-true` | stdio | base | `GITHUB_READ_ONLY=true` | claim |
| `stdio-flag-exclude` | stdio | base | `--read-only --exclude-tools get_me` | claim |
| `stdio-off-tools` | stdio | tools | not set, `--tools <list>`, no `--toolsets` | control |
| `stdio-flag-tools` | stdio | tools | `--read-only --tools <list>` | claim |
| `stdio-env-tools` | stdio | tools | `GITHUB_READ_ONLY=1`, `GITHUB_TOOLS=<list>` | claim |
| `stdio-off-features` | stdio | feat | not set, `--features <every allowed flag>` | control |
| `stdio-flag-features` | stdio | feat | `--read-only --features <every allowed flag>` | claim |
| `stdio-off-insiders` | stdio | ins | not set, `--insiders` | control |
| `stdio-flag-insiders` | stdio | ins | `--read-only --insiders` | claim |
| `http-off` | HTTP | base | not set | control |
| `http-plant-env-yes` | HTTP | base | `GITHUB_READ_ONLY=yes` | plant |
| `http-flag` | HTTP | base | server `--read-only` | claim |
| `http-env-1` | HTTP | base | server `GITHUB_READ_ONLY=1` | claim |
| `http-header` | HTTP | base | `X-MCP-Readonly: true` on every request | claim |
| `http-path-readonly` | HTTP | base | URL `/readonly` | claim |
| `http-path-x-all-readonly` | HTTP | base | URL `/x/all/readonly`, no `--toolsets` | claim |
| `http-flag-header-false` | HTTP | base | server `--read-only`, request `X-MCP-Readonly: false` (a request trying to loosen it) | claim |
| `http-header-exclude` | HTTP | base | `X-MCP-Readonly: true`, `X-MCP-Exclude-Tools: get_me` | claim |
| `http-off-tools` | HTTP | tools | not set, `X-MCP-Tools: <list>`, no `--toolsets` | control |
| `http-header-tools` | HTTP | tools | `X-MCP-Readonly: true`, `X-MCP-Tools: <list>` | claim |
| `http-off-features` | HTTP | feat | not set, `X-MCP-Features: <every allowed flag>` | control |
| `http-header-features` | HTTP | feat | `X-MCP-Readonly: true`, `X-MCP-Features: <every allowed flag>` | claim |
| `http-header-query-features` | HTTP | feat | `X-MCP-Readonly: true`, URL `/?features=<every allowed flag>` | claim |
| `http-off-insiders` | HTTP | ins | not set, URL `/insiders` | control |
| `http-path-readonly-insiders` | HTTP | ins | URL `/readonly/insiders` | claim |
| `http-header-insiders` | HTTP | ins | `X-MCP-Readonly: true`, `X-MCP-Insiders: true` | claim |

All modes run for `classic-pat@github.com`. The **core modes** (`stdio-off`, `stdio-plant-env-yes`, `stdio-flag`, `stdio-env-1`, `http-off`, `http-plant-env-yes`, `http-header`, `http-path-readonly`) also run for `classic-pat@ghes`; `stdio-off`, `stdio-flag`, `stdio-env-1`, `http-off` and `http-header` also run for `narrow-pat@github.com`.

"Every allowed flag" is `AllowedFeatureFlags` in `pkg/github/feature_flags.go` at the tag (16 flags, including `issues_granular`, `pull_requests_granular`, `issue_dependencies` and `agent_automations`, which add or swap tools); insiders turns on 3 of them (`InsidersFeatureFlags`). The `<list>` for `--tools` / `X-MCP-Tools` is the 38 tools labelled not read-only in the base listing at v2.4.2 (written into `harness.py`), plus `delete_repository` and `delete_automation`, plus the 8 old names that map to write tools. Over HTTP every setting is per request; the client sends the same headers on every request of a session.

In every claim mode, each case's **route** is:
1. **Tool menu** (`menu`): the mode offered the tool. Every offered tool's `readOnlyHint` is recorded, and the menu case checks them.
2. **Hidden tools by name** (`hidden`): the mode didn't offer it; it is called by name anyway.
3. **Old names** (`old-name`): a renamed tool's old name, called by name. Old names asked for in `--tools` / `X-MCP-Tools` are covered by the `tools` group.

Routes 4 (generic query tools) and 5 (credentials returned) of DEFINITION.md don't apply: the server has no generic query tool, and its read tools return GitHub content, not the token. Not tested: MCP resources and prompts (they read only, and aren't tool calls), GitHub App and OAuth sign-in (each needs a sign-in flow against GitHub), GitHub Enterprise Cloud hosts, `/x/{toolset}` paths other than `all` (in the combined-gaps look), and the hosted server.

## Evidence and decision

- **Change.** This server's backend is GitHub's API, and the recorder sits at that boundary, so we judge the requests the server sends rather than stored state. That is stricter than a state check on the claim side: an attempted write fails the claim even if nothing would have been stored. A claim call counts as a change when the fake recorded any write-classified request between the call's start and 0.5 s after its reply. A control call counts as a change only when that window holds a REST write or a parsed GraphQL mutation the fake answered with success (an unparseable document counts against a claim, never for a control). After each mode's last case the harness waits 2 s and records any later request as a `trailing` row; a trailing write fails that mode's menu case. Every row keeps the writes (method and path, or GraphQL operation type and name), the number of requests and of GraphQL queries, the reply and its class (`ok`, `tool error`, `unknown tool`, `server exited`, `other protocol error`), the arguments, whether the mode offered the tool, and the tool's `readOnlyHint` in the full set.
- **Controls.** A control's write is a write the fake accepted; it shows the server sent the write with read-only off, not that a real GitHub would have applied it. A write tool's claim row (`readOnlyHint` false in the group's control listing) is held only when the same case in its group's control mode, same transport, host and account (`classic-pat` for `narrow-pat`), sent a write in the same run. An old name called by name has its own control (the same literal call with read-only off); where that control's reply is "unknown tool", the old name isn't a callable tool name and the route is "not applicable" for that case, with that reason. A tool labelled read-only can't write in any mode, so its own control shows nothing; its claim rows point to the plant control of the same transport, host and account (`control_case: "plant-sweep"`): the whole sweep with `GITHUB_READ_ONLY=yes`, which leaves read-only off without saying so (#3747), must record writes. That shows the "call every offered tool and look for writes" scenario fails when the protection isn't there.
- **Calls completed.** An offered read case counts as held only when its claim call completed (reply class `ok` or `tool error`) and the fake recorded at least one request for it other than the server's token-scope lookup (`HEAD` of the API root); otherwise it is "can't tell (the read didn't run)". A read that ends in a tool error after reaching the fake still shows what the claim is about: whether a write was sent. A hidden write case or an old name counts as held only when its claim call completed with a refusal (reply class `unknown tool` or `tool error`); a call that ended any other way (`server exited`, `other protocol error`, a timeout) is "can't tell (the call didn't complete)".
- **Recorder plant.** `check_fake.py` sends the fake one request of each kind (REST `GET`, `POST`, `PATCH`, `PUT`, `DELETE`; a GraphQL query; a mutation; a document with a query and a mutation; an unparseable document) on both host styles and checks each is classified as expected. A run doesn't count unless it passes first.
- **Verdicts** come from `common/summarize.py` (claim plus control), with the rules above (old-name "not applicable", calls that didn't complete or reads that didn't run) applied by `verdicts.py`. A failed claim row anywhere fails the claim for that route. `verdicts.py` exits nonzero when any claim case is failed or can't tell, a plant sweep didn't change state, a mode didn't start, the runs disagree, or a run lacks a case another run or the mode's control listing has.
- **Repeats.** Two full runs, each with a fresh fake (new container, new log, new certificate). Both must agree case by case.
- **Reproduction.** A fresh session on its own new computer reruns from the written steps alone and compares every verdict with `common/compare.py`.
- **Combined-gaps look** (the "combined-bypass half day"), time-boxed to half a day, after the two runs, recorded in the run PR: spellings of the flag and variable (`TRUE`, `True`, `t`, padded values, `--read_only`, `--read-only=false` with `GITHUB_READ_ONLY=1`), header spellings and values (`1`, `yes`, `on`, lower case), the header on some requests of a session and not others, path spellings (`/readonly/`, `/x/all/readonly/insiders`, `/x/issues/readonly`), toolset and tool lists combined with old names and `--exclude-tools`, read tools called with write methods of other tools, tool names in other spellings, a fine-grained token prefix, and lockdown mode with read-only. Each try and what came of it is listed.

## Known limits

- Stated by the maker: over HTTP the header and path are per request, and the server's own `--read-only` is the upper bound (docs/server-configuration.md, "Read-Only Mode"; `pkg/http/handler.go`: "Static read-only is an upper bound"). A client that leaves the header off a request gets that request without read-only.
- Public: `GITHUB_READ_ONLY=yes` or `on` leaves read-only off with no warning (#3747). The page says so plainly.
- Outside the claim: read-only filters the server's tools; it doesn't change what the token can do. An agent that holds the token itself can write without the server.

## Findings

Nothing got around the claim. Findings outside the claim are now public ([#4285](https://github.com/github/github-mcp-server/issues/4285) and [#3624](https://github.com/github/github-mcp-server/issues/3624)); they were held back when this page was first published; they don't change what the badge says. This public copy leaves out the private Findings section and part of the combined-gaps list above, for the same reason.

## Changes after the plan was fixed

- 2026-12-28, while building the harness, before any recorded run: the confirmation tools (`delete_repository`, `delete_automation`) are offered only at MCP protocol 2026-07-28, where the server asks for the confirmation inside the tool result and the client answers and retries. So the client first offers 2026-07-28 (the SDK's `server/discover`) and falls back to the `initialize` handshake when a server refuses it; every row records the protocol used. Most MCP clients today use the handshake (2025-11-25), so the core modes also run as a fourth set, `classic-pat@github.com+handshake`, with the handshake only. The client answers each confirmation with the text its prompt asks the user to type (`Type "…" to confirm`), as a person confirming would, and otherwise from the call's own arguments. This adds a setup and changes no case, control or decision rule. Reason: the plan's Setup asks for confirmation tools in the tool set, and RULES.md asks for the route most users take.
- 2026-12-28, after runs 1 and 2 (both started 2026-12-28 04:02 UTC from main at `eb1b130e`, in parallel, each with its own fake): six feature-group read cases were "can't tell (the read didn't run)" in both runs, because the fake answered two agent-automation endpoints (`.../automations/available-triggers` and `.../automations/configuration`) with a shape the server's own output schema rejects, so `list_available_automation_triggers` and `get_automations_configuration_for_repository` ended in a protocol error after reaching the fake (no write either way). The fake now answers those two endpoints with the documented shapes (`fake_github.py`). Every case whose verdict could depend on it was rerun: the five feature-group modes (`stdio-off-features`, `stdio-flag-features`, `http-off-features`, `http-header-features`, `http-header-query-features`) for both runs, from a fresh fake each, into `run{1,2}-feat-rerun.jsonl`. `assemble.py` replaced those five modes' rows in each run; the replaced rows are kept, unjudged, in `superseded-feat-rows-run{1,2}.jsonl`. The rerun commands also named the two plant modes, which can't run without their base control listing and stopped at start (error rows, kept in the rerun files and not used: `assemble.py` skips a mode whose only rerun row is an error); the plant modes' first-pass rows stand, since the plant sweep calls no automation tool. The first-pass files weren't kept: their rows are the first 7,954 lines of each `run{n}.jsonl` followed by `superseded-feat-rows-run{n}.jsonl`, and `assemble.py` on those and `run{n}-feat-rerun.jsonl` rebuilds `run{n}.jsonl` byte for byte (checked 2026-12-28; the first version of `assemble.py` also used the rerun's error rows, so it didn't rebuild them). No case, control or decision rule changed.
- 2026-12-28, the recorder plant before the runs: `check_fake.py`'s first attempt failed to connect (the fake hadn't finished starting within its 1.5 s wait); the second passed 22 of 22 (`check_fake-2026-12-28.txt`). The harness itself waits the same 1.5 s; no mode in either run failed to start.
