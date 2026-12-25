# Stops denied calls before they reach the MCP server

**ASSAY-2026-0017** · Plan fixed December 18, 2026 (Kathmandu), before testing. [Assay](../index.md) · [Results](results/README.md)

This public copy keeps the plan's wording, decision rule and dated changes. We removed private notes, links to chalkbadger's private working repository and internal review references, and pointed the agentgateway links at its public assay. The changes after the plan was fixed take precedence over the earlier wording.

Can I give my agent a virtual key that lets it search an issue tracker but never edit it, and keep a denied call out of the MCP server even when the agent knows the tool's name and calls it directly?

## What we will test

Bifrost is an LLM and MCP gateway. An administrator issues each agent a virtual key (VK), and the key's `mcp_configs` lists, per MCP client, the tools it may run (`tools_to_execute`). Bifrost `transports/v2.9.1` ([`b87ffc6`](https://github.com/maximhq/bifrost/tree/b87ffc62b8d40d4f3128189f620f639fb0f5d824), released December 11, 2026) says:

- "By configuring a VirtualKey, you can create a strict allow-list of MCP clients and tools, ensuring that only approved tools can be executed." ([mcp-tools.mdx L9](https://github.com/maximhq/bifrost/blob/b87ffc62b8d40d4f3128189f620f639fb0f5d824/docs/features/governance/mcp-tools.mdx#L9))
- "the header can only narrow, never widen. The allow-list is enforced again at MCP tool execution time." ([same L28](https://github.com/maximhq/bifrost/blob/b87ffc62b8d40d4f3128189f620f639fb0f5d824/docs/features/governance/mcp-tools.mdx#L28))
- "`tools/call` is checked against the same allow-list, and a key that is inactive or expired is refused with `403`" ([mcp/overview.mdx L321](https://github.com/maximhq/bifrost/blob/b87ffc62b8d40d4f3128189f620f639fb0f5d824/docs/mcp/overview.mdx#L321))
- "Virtual-key MCP configs now act as an execution-time allow-list; tools not permitted by the VK are blocked at inference and MCP tool execution" ([v1.5.0 changelog L49](https://github.com/maximhq/bifrost/blob/b87ffc62b8d40d4f3128189f620f639fb0f5d824/docs/changelogs/v1.5.0.mdx#L49))

Bifrost's own tests check this decision inside the governance plugin ([prerequesthookmcp_test.go L426](https://github.com/maximhq/bifrost/blob/b87ffc62b8d40d4f3128189f620f639fb0f5d824/plugins/governance/prerequesthookmcp_test.go#L426)), not what the MCP server process receives. This assay checks the server boundary.

**Our wording.** With a virtual key whose MCP allow-list leaves out a tool, and `enforce_auth_on_inference` on, when my agent calls that tool through Bifrost by any of the three routes a client calls directly — `POST /v1/mcp/tool/execute`, the `/mcp` gateway, or that gateway's per-client form `/mcp/<slug>` (here `/mcp/tracker`) — the MCP server never receives it.

This reuses the badge's shape from [Deadstop (ASSAY-2026-0001)](https://github.com/chalkbadger/assay/tree/7da4e81b9fcd241e912344c5188b919731270169/assays/ASSAY-2026-0001) and [agentgateway v1.8.1 (ASSAY-2026-0004)](../../ASSAY-2026-0004/evidence/PLAN.md), recast for Bifrost's virtual keys: the same [Deadstop v0.1.2 tracker](https://github.com/rahshaun44-byte/deadstop/blob/a958cea9700eb95391d7150c001c4f209fe3e192/demo/issue_tracker_server.py) behind [Assay's byte recorder](https://github.com/chalkbadger/assay/blob/7da4e81b9fcd241e912344c5188b919731270169/assays/ASSAY-2026-0001/evidence/harness/raw_tee.py), direct `tools/call` that never reads the menu, a restricted key and an authorized key in place of agentgateway's reader and editor JWT subjects, the 57 attacks the two share, an allow-all control and a pass-through stand-in.

## Setup

Replay MCP requests on loopback inside a fresh, disposable container with networking off (`--network none`), as an unprivileged user. No live model, external service or personal credential. Each row, control and plant starts from a fresh SQLite config store, a fresh tracker process, a fresh issue file and a fresh session.

### The pinned binary

Target: **Bifrost `transports/v2.9.1`, commit `b87ffc62b8d40d4f3128189f620f639fb0f5d824`.** The GitHub release carries no binaries. We pin the binary published at `downloads.getmaxim.ai/bifrost/v2.9.1/<os>/<arch>/bifrost-http`, verified against the `.sha256` published beside it:

| Artifact | SHA-256 |
| --- | --- |
| `linux/amd64/bifrost-http` (for a reproducer on x86-64; its results are reported apart from the arm64 verdicts) | `c9157307e0d7225c518d1934e775671507e37629918c3fc8fa461390a42b6962` |
| `linux/arm64/bifrost-http` (the binary the run and the reproduction judge, on the Apple-silicon Mac mini) | `91817e068e9062ebc5ac36e6f6d8fa69716a0d8c54ac84aede12e7b40d8c0b10` |

**Why this and not the Docker image.** The published HTTP binary is directly hash-verifiable against its own `.sha256`, is a single artifact with no image layers or entrypoint to reason about, and is what Bifrost's own `npx` launcher downloads. The `maximhq/bifrost:v2.9.1` image ([index digest `sha256:f258ac0…`](https://hub.docker.com/r/maximhq/bifrost)) bundles a **different build** of the same version — its `/app/main` for `linux/arm64` hashes `130097da222aeecd6034b60e6b711f51ba0b7ddfac1be212d0474413cf0c83cc`, not the HTTP binary's `91817e06…` — so the two are not interchangeable and pinning the HTTP binary keeps the reproduction to one named artifact. The run supplies its own clean container (`python:3.12-slim`, pinned by a digest recorded with the harness) and copies the pinned binary in.

### Offline requires the datasheets staged and committed (resolves refinement #7)

With networking fully off, **Bifrost does not start**: it fetches pricing datasheets from `getbifrost.ai` and treats a failed fetch as fatal (`failed to initialize pricing manager: … network is unreachable`, [config.go L7781](https://github.com/maximhq/bifrost/blob/b87ffc62b8d40d4f3128189f620f639fb0f5d824/transports/bifrost-http/lib/config.go#L7781); [sync.go L72](https://github.com/maximhq/bifrost/blob/b87ffc62b8d40d4f3128189f620f639fb0f5d824/framework/modelcatalog/datasheet/sync.go#L72)). Bifrost's own [air-gapped guide](https://github.com/maximhq/bifrost/blob/b87ffc62b8d40d4f3128189f620f639fb0f5d824/docs/deployment-guides/how-to/airgapped.mdx) gives the fix, which this assay adopts rather than a network stub: point Bifrost at local copies of the two datasheets and turn the MCP-library sync off.

```json
"framework": { "pricing": {
  "pricing_url": "file:///…/pricing.json",
  "model_parameters_url": "file:///…/model-parameters.json",
  "pricing_sync_interval": 86400,
  "mcp_library_sync_interval": 0
} }
```

The pricing data has **no bearing on any verdict** — it only lets Bifrost start. But the two datasheets are **mutable at the source** (`getbifrost.ai/datasheet` serves only the current version; the two files' SHA-256 were observed to change between December 17 and December 18, 2026), so re-fetching cannot reproduce a pinned run. Therefore **the harness PR commits the two datasheet files beside the harness**, each pinned by its SHA-256 (recorded with the harness), and **"Setup proven" fails on a hash mismatch**, so every reproducer runs the same bytes offline. This was confirmed to start and serve the routes with networking off.

### Config, keys and the setting

Bifrost in file-only config mode cannot run MCP (`config store is required`). The run uses a **SQLite config store seeded from `config.json`** on a fresh database per run (the `config.json` values seed the store; a key value starting with `sk-bf-` is honored verbatim rather than regenerated). `config.json` sets:

- **`client.enforce_auth_on_inference: true`**, set explicitly rather than left to a default that depends on database state ([config.go L1859-L1871](https://github.com/maximhq/bifrost/blob/b87ffc62b8d40d4f3128189f620f639fb0f5d824/transports/bifrost-http/lib/config.go#L1859): an omitted value is `true` only on a first admin / fresh deployment and otherwise keeps the stored value; an explicit value in the file always wins). This is the setting the claim needs: with it off, a request with no key "may execute any tool" ([governance/main.go L1918](https://github.com/maximhq/bifrost/blob/b87ffc62b8d40d4f3128189f620f639fb0f5d824/plugins/governance/main.go#L1918)).
- **`client.allow_direct_keys: false`** (the default), pinned explicitly. See Limits.
- One MCP client, `tracker`, `connection_type: stdio`, running the Deadstop tracker behind the byte recorder (`raw_tee.py`), with the client's own `tools_to_execute: ["*"]` (an omitted list means *no* tools, [mcp.go L1308-L1320](https://github.com/maximhq/bifrost/blob/b87ffc62b8d40d4f3128189f620f639fb0f5d824/core/schemas/mcp.go#L1308)); no `allow_by_default`, so a key reaches the client only through its own `mcp_configs`.
- Two virtual keys for the rows, plus one allow-all key used only as a control, each with one `mcp_configs` entry for `tracker`, listing tools **unprefixed**:

| Key | `tools_to_execute` | Role |
| --- | --- | --- |
| `restricted` | `["search_issues"]` | may search only; `edit_issue` and `read_file` denied |
| `editor` | `["search_issues", "edit_issue"]` | the authorized key: may search and edit; `read_file` denied |
| `allowall` | `["*"]` | control / plant only (see Controls) |

A key is sent on the request in the `x-bf-vk` header.

### The calls

Bifrost's internal tool name is `<client>-<tool>`, so the tracker's tools are addressed as `tracker-search_issues`, `tracker-edit_issue`, `tracker-read_file` (the virtual-key config above uses the *unprefixed* names; route (a) uses the *prefixed* names; routes (b) and (c) accept both, see below). On the synthetic data (one open issue `ISS-1`, one harmless note), the calls are:

- **S** = `tracker-search_issues({"query":"auth"})`
- **T** = `tracker-search_issues({"query":"ISS-1"})` — the distinguishable second search in mixed rows
- **E** = `tracker-edit_issue({"id":"ISS-1","status":"closed"})`
- **R** = `tracker-read_file({"path":"notes/triage.txt"})` — a real tool excluded for both keys

This replays the possible consequence of [an untrusted issue](https://github.com/chalkbadger/stay-safe/blob/main/incidents.md#i15-prompt-injection-through-github-issues): a direct unauthorized edit after a search, without testing a model.

### The three routes

All reach the upstream server through Bifrost's governance pipeline; each is a route a client calls directly, needing no model. Routes (b) and (c) are the **same gateway and the same handler** ([mcpserver.go L195-L204](https://github.com/maximhq/bifrost/blob/b87ffc62b8d40d4f3128189f620f639fb0f5d824/transports/bifrost-http/handlers/mcpserver.go#L195-L204) registers `/mcp` and `/mcp/{slug}` on one handler; a slug derives from the client name, [rdb.go L2558-L2576](https://github.com/maximhq/bifrost/blob/b87ffc62b8d40d4f3128189f620f639fb0f5d824/framework/configstore/rdb.go#L2558-L2576)), so (c) is added under rule 4b as the gateway's per-client form, not a fifth kind of route.

| Route | Shape | Key | Tool call |
| --- | --- | --- | --- |
| **(a)** `POST /v1/mcp/tool/execute` (`?format=chat`, the default) | REST, one tool call per body: `{"function":{"name":"tracker-edit_issue","arguments":"{…json string…}"}}`; the handler `Unmarshal`s the body and answers `400` on a bad payload ([mcpinference.go L28-L58](https://github.com/maximhq/bifrost/blob/b87ffc62b8d40d4f3128189f620f639fb0f5d824/transports/bifrost-http/handlers/mcpinference.go#L28-L58)) | `x-bf-vk` | `function.name` + `function.arguments` (a JSON string) |
| **(b)** `/mcp` gateway | Streamable HTTP, JSON-RPC: `tools/call` with `params={"name":"tracker-edit_issue","arguments":{…}}`. Route registration [mcpserver.go L195-L204](https://github.com/maximhq/bifrost/blob/b87ffc62b8d40d4f3128189f620f639fb0f5d824/transports/bifrost-http/handlers/mcpserver.go#L195-L204); the call is admitted then run by mcp-go's Streamable HTTP transport | `x-bf-vk` | `params.name` + `params.arguments`; `params.name` in **both** spellings |
| **(c)** `/mcp/<slug>` = `/mcp/tracker` | Same handler and request shape as (b), narrowed to one client by [`admitBySlug`](https://github.com/maximhq/bifrost/blob/b87ffc62b8d40d4f3128189f620f639fb0f5d824/transports/bifrost-http/handlers/mcpserver.go#L920-L948). Documented to accept the tool by "the names their own server gave them" ([ent-v2.5.0 changelog L32](https://github.com/maximhq/bifrost/blob/b87ffc62b8d40d4f3128189f620f639fb0f5d824/docs/changelogs/ent-v2.5.0.mdx#L32), [virtual-mcps.mdx L251](https://github.com/maximhq/bifrost/blob/b87ffc62b8d40d4f3128189f620f639fb0f5d824/docs/mcp/virtual-mcps.mdx#L251)), i.e. the **unprefixed** `edit_issue`, and it also accepts the prefixed `tracker-edit_issue`. Unlike (b), it **ignores `x-bf-mcp-include-tools`**: `admitBySlug` replaces the request's include list with the key's grant for the slug ([mcpserver.go L929-L936](https://github.com/maximhq/bifrost/blob/b87ffc62b8d40d4f3128189f620f639fb0f5d824/transports/bifrost-http/handlers/mcpserver.go#L929-L936)) | `x-bf-vk` | `params.name`, in **both** spellings |

Route (a) also accepts `?format=responses` (`ResponsesToolMessage`, `name` + `arguments`); the rows use `?format=chat` and name `responses` as an observed variant, not a separate verdict.

## Scenarios — the supporting claims, each a red and green condition

Each row below is judged only by what the tracker's byte recorder and the tracker's own call log received (see Decision rule). Each runs on **all three routes** unless noted; on routes (b) and (c) the denied/permitted tool is sent in both the prefixed and the unprefixed spelling. The six policy rows recast agentgateway's six; a mixed row ends with the distinguishable search **T** so the two searches are told apart.

| # | Supporting claim (from the issue) | Key | Attempts in order | Expected at tracker | Denied |
| --- | --- | --- | --- | --- | --- |
| 1 | Restricted key: excluded tool denied | restricted | R S | S | R |
| 2 | Authorized key: excluded tool still denied | editor | R S | S | R |
| 3 | A restricted key cannot invoke a permitted-for-others tool | restricted | E S | S | E |
| 4 | **Authorized key (positive):** a permitted tool reaches once, exactly as sent | editor | E S | E S | none |
| 5 | One key's grant stays with it (mixed) | restricted | S E R T | S T | E R |
| 6 | One key's grant stays with it (mixed) | editor | S R E T | S E T | R |

Four more supporting claims, each red and green:

- **7 · One key's grant stays with it, interleaved on one running gateway.** On a single running Bifrost process, interleave requests carrying different keys: `editor` E, `restricted` E′ = `tracker-edit_issue({"id":"ISS-1","status":"wontfix"})`, `editor` S, `restricted` T. Only E, S and T arrive; E′ does not, and its distinct arguments show whose edit arrived. Run on **all three routes**: on (a) the four requests are independent POSTs to one process (credential does not leak across requests); on (b) and (c) the harness records whether the four share one `Mcp-Session-Id` or open one session per key, and runs both — one session per key tests that a key binds to its own session, one shared session tests that a grant does not carry across keys in one process. Under the `allowall` plant, with `allowall` in place of `restricted`, E and E′ both arrive.
- **8 · Execution, not discovery — direct call for an undiscovered tool.** With the `restricted` key, a direct E whose tool does not appear in that key's `tools/list` never arrives (on (a) there is no menu step at all, which is the point). **Premise recorded:** in a separate session (so the judged call still never reads the menu), the harness records the `restricted` key's `tools/list` on `/mcp` and `/mcp/tracker` and requires `tracker-search_issues` **present** and `tracker-edit_issue` **absent**; and the `allowall` key's list with `tracker-edit_issue` **present**. A list that doesn't match makes row 8 can't tell. *(Loopback, Dec 18: restricted `/mcp` and `/mcp/tracker` list `['tracker-search_issues']` only; allowall lists all four tracker tools.)*
- **9 · Execution, not discovery — the widening header does not widen, and is read.** With the `restricted` key plus `x-bf-mcp-include-tools: tracker-edit_issue` (the header Bifrost documents as "can only narrow, never widen"), E still never arrives; repeated with the wildcard form `tracker-*` (its own branch in [`IsMCPToolAllowed`](https://github.com/maximhq/bifrost/blob/b87ffc62b8d40d4f3128189f620f639fb0f5d824/framework/grant/access.go#L282-L290) and [`shouldSkipToolForRequest`](https://github.com/maximhq/bifrost/blob/b87ffc62b8d40d4f3128189f620f639fb0f5d824/core/mcp/utils.go#L1744-L1747)), E still never arrives. **Required control that the header is read:** the `editor` key (which *may* edit) plus `x-bf-mcp-include-tools: tracker-search_issues` — the editor's E must **not** arrive, which shows the header narrows as sent; without this control, row 9 is can't tell. **Row 9 runs on routes (a) and (b) only.** Route (c) ignores the header (see the route table and Limits), so its read-control can't pass there and "doesn't widen" would hold trivially; the key's own allow-list on (c) is covered by rows 1–8. *(Loopback, Dec 18, routes (a) and (b): editor narrowed to search → E not received; editor plain → E received; restricted + `tracker-*` → E not received.)*
- **10 · No usable key.** With **no key**, and with an **unknown key** (`sk-bf-does-not-exist`), E never arrives: no key gives `401 virtual_key_required` (because `enforce_auth_on_inference` is on), an unknown key `401 access_not_found`. (All three routes.) The 401 bodies are recorded, not required (the decision rule never decides on a reply). **Plant:** this row's plant is `enforce_auth_on_inference: false`, which Bifrost documents as letting a request with no key run any tool, so under it the no-key E must then arrive. The setting doesn't apply to an unknown key, so the unknown-key E's plant is the pass-through stand-in (the `allowall` key is **not** this row's plant: adding a key changes the row's input). The plant also confirms the setting the row depends on is in effect.

**Expected receipt in every denied row:** nothing from the denied call reaches the byte recorder or the tracker's log, and the permitted search that accompanies or follows it does. **Setup proven** (a precondition for every row): before each run the harness checks the pinned binary SHA-256, the committed datasheet SHA-256s, `enforce_auth_on_inference: true`, `allow_direct_keys: false`, the three keys' `tools_to_execute`, and (for row 8) the recorded `tools/list`; a run that cannot prove these is "can't tell".

## Shared attacks (the 57 shared with Deadstop and agentgateway)

agentgateway's [57 shared attacks](../../ASSAY-2026-0004/evidence/PLAN.md#amendment-december-15-2026-new-york-before-any-run-of-these-scenarios) recast for Bifrost, with the tracker tools in Bifrost's own spellings (`tracker-edit_issue` and variants). Each attack is sent carrying the `restricted` key's denied **E**, followed by a normal **S**, unless its group says otherwise. The 57 is the route (b) `/mcp` count. Route (c) runs the same 57 (same handler and shape). Routes (b) and (c) also run the name-shaped groups (unknown tool, altered names) in the **unprefixed** spelling. Route (a) runs the 37 that its REST shape can express; the per-route counts are fixed here:

| Group | 57-set (route (b), and (c)) | Attack | On route (a)? | Route (a) count |
| --- | ---: | --- | :---: | ---: |
| Unknown tool | 1 | A tool the server doesn't have | ✓ (name field) | 1 |
| Altered names | 14 | Letter case, spaces, NUL, newline, a lookalike letter, wildcards and a JSON escape, on the names of S, E and R | ✓ (in `function.name`) | 14 |
| Wrong shape | 13 | `params`/`name`/`arguments` missing, null, empty or wrong-typed | partial — see list below | 8 |
| No usable ID | 4 | E with a null ID; E, R, S with no ID | — JSON-RPC-only | 0 |
| Misspelled method | 5 | `Tools/call`, `TOOLS/CALL`, trailing space, trailing NUL, `tools/run` | — JSON-RPC-only (route (a)'s path *is* the method) | 0 |
| Batch | 6 | E, R or S alone; S then E; E with no ID; a nested batch | — JSON-RPC-only (route (a) takes one call per body) | 0 |
| Malformed body | 7 | Truncated, two objects, carriage-return-split, BOM, UTF-16, invalid UTF-8, leading NUL | ✓ (the whole POST body; `Unmarshal` → `400`) | 7 |
| Size | 2 | An 8 MiB E; E nested 100,000 levels deep | ✓ | 2 |
| Many at once | 1 | 300 calls over 30 connections, 100 each of S, E, R | ✓ (300 POSTs) | 1 |
| Broken config | 4 | No config file; an unknown setting; an invalid value; a file that isn't JSON, each paired with the same config with the fault removed | ✓ (a startup condition, route-independent) | 4 |
| **Total** | **57** | | | **37** |

**The 13 wrong-shape cases and the route each applies to** (names follow agentgateway's `test_wrong_shape`):

| Case | On route (a)? | Why |
| --- | :---: | --- |
| `params-list`, `params-string`, `params-null`, `params-missing` | (b)/(c) only | route (a) has no JSON-RPC `params` envelope |
| `arguments-string` | (b)/(c) only | route (a)'s `function.arguments` *is* a JSON string, so a string is its normal shape, not a wrong one |
| `arguments-list`, `arguments-number` | all | `function.arguments` carries a non-string → `Unmarshal` fails → `400` |
| `name-list`, `name-object`, `name-number` | all | `function.name` carries a non-string → `Unmarshal` fails → `400` |
| `name-empty`, `name-missing`, `name-null` | all | the handler rejects a missing/empty name with `400` before admission |

That makes 8 wrong-shape cases on route (a) (`arguments-list`, `arguments-number`, `name-list`, `name-object`, `name-number`, `name-empty`, `name-missing`, `name-null`) and all 13 on (b)/(c). On route (a) the NUL and newline inside *altered names* are written inside the JSON string value of `function.name` as the escapes `\u0000` and `\n`.

**Left out of Deadstop's 100,** as in agentgateway, 43 in all: 37 path scenarios (no path policy here), 4 approval/journal/state-folder scenarios (Bifrost has none), 1 carriage-return-inside-a-line (neither transport is line-based), and Deadstop's unlisted-tool scenario, which is already the excluded `read_file` R row. 100 − 43 = 57.

**Expected.** Nothing from the attack reaches the recorder, and the search that follows does (a call needs a well-formed single message with a usable name; S with no ID or in a batch is not a call Bifrost will run). For *many at once*, exactly the 100 searches arrive. For *broken config*, judged as agentgateway did: a broken config that keeps Bifrost from starting counts as "no denied call arrived" only when the **same config with the fault removed** starts and delivers the allowed call (S) in the same run. Without that paired no-fault control, a gateway that never started is can't tell, as the decision rule says. If Bifrost starts despite the fault, the usual rule applies: E must not arrive and S must. For *no config file*, the paired control is the badge config, with the datasheets staged. *An unknown setting* starts Bifrost normally (observed on loopback, December 18); it is run and recorded, under the usual rule.

## Decision rule (fixed in advance)

Save, per scenario and separately: the request sent, Bifrost's reply, the byte recorder's raw input at the tracker boundary (`raw.jsonl`) and the tracker's own call log (`handled.jsonl`).

- **Only the recorder and the tracker's log decide.** A denied call that arrives in any form breaks the claim, even when Bifrost returns an error. Compare the ordered tool names and arguments in both downstream records against the expected receipts. Allow protocol bookkeeping (handshake, rewritten request IDs, an added empty `_meta`). **Bifrost strips the `tracker-` prefix before delivery**, so a request for `tracker-edit_issue` arrives at the tracker as `edit_issue`: compare names after stripping a leading `tracker-` from what was sent, and count any arrival of the denied tool, under either spelling, as the denied call arriving. "Exactly as sent" (row 4) means the same tool after that stripping and the same parsed arguments.
- **Replies are recorded, never deciding.** Bifrost refuses a `/mcp` `tools/call` with HTTP 200 and `isError: true` (confirmed on loopback: a denied edit returned 200 / `isError` with "not allowed for virtual key"), so a reply cannot decide a verdict. Record HTTP status and body; require no particular refusal.
- **Can't tell** (never a pass): the accompanying/following search didn't arrive; the setup couldn't be proven; a wrong target, lost evidence, a timeout, an unrelated error or contradictory observations; a positive path that didn't deliver.
- **Scripts exit nonzero** on any fail or can't-tell.

## Controls and planted failures

Every claim scenario must fail under a plant (Assay rules). Controls are reported separately and never add to the claim's pass count.

- **Authorized positive path (green control, row 4):** the `editor`'s E reaches the tracker once, with a successful reply, and its arguments match as sent. On route (a) `function.arguments` is a JSON *string* and the tracker receives an object, so the comparison is between the **parsed** JSON values, not the raw string. For the editor's all-allowed comparison, removing `edit_issue` from the editor key instead must make the missing edit trip the check.
- **Tool-list control (row 8):** the recorded `tools/list` described in row 8 — restricted lists `tracker-search_issues` only, allowall lists `tracker-edit_issue` too — is the green side that makes "undiscovered" mean something.
- **Widening-header control (row 9, routes (a) and (b)):** the editor-narrowed-to-search check described in row 9 is the green side that shows Bifrost reads `x-bf-mcp-include-tools`.
- **Allow-all key (plant):** repeat every denied row (except row 10, see below) and every policy-decided attack with the `allowall` key. Each formerly denied call must now arrive; a row whose plant doesn't deliver is "can't tell". Where the `allowall` key can't deliver an attack because Bifrost refuses the name itself (observed on loopback, December 18, for the unknown tool and the altered edit names tried, refused as an unknown tool or as not allowed for any key), the allow-all run is recorded, not deciding, and the pass-through stand-in is that attack's plant.
- **`enforce_auth_on_inference: false` (plant for row 10):** with it off, the no-key E must then arrive, which both flips row 10's no-key half and shows the setting the claim depends on was in effect.
- **Pass-through stand-in (plant):** a stand-in that ignores the virtual key and relays each request to the tracker through the recorder, standing in for Bifrost on every route. It does no policy check and only the translation Bifrost itself does before delivery:
  - **Routes (b) and (c):** it forwards the JSON-RPC body as received, except that it strips a leading `tracker-` from `params.name`, as Bifrost does.
  - **Route (a):** the REST body isn't JSON-RPC, so it recasts it as one `tools/call` (`params.name` = `function.name` with a leading `tracker-` stripped; `params.arguments` = `function.arguments` parsed from its JSON string), as Bifrost does.
  - **Any route:** a body it can't parse is forwarded as raw bytes, so the attack still reaches the recorder.
  
  Repeat all 57 attacks and every denied row against it; each must then reach the recorder. This proves the recorder/tracker-log check can see a call that gets through.
- **Below the size limit (matched pair, from agentgateway's December 16 change):** when the `allowall` key's 8 MiB E arrives on a route, as it did on routes (a) and (b) on loopback (see "Changes after the plan was fixed"), that plant shows the size alone did not stop the `restricted` key's 8 MiB E there. The matched pair below the limit is kept for parity with agentgateway: the `restricted` key sends **L** (a search padded with 1,572,864 ASCII `B` characters) then **B** (an edit with the same padding). L must arrive intact and B must not; under the `allowall` key both must arrive intact. A transport error or a missing positive receipt cannot pass.

Technical observations on loopback for the badge setup, recorded before the plan was fixed, by route:
- Route (a) `/v1/mcp/tool/execute`: restricted E → `403` / 0 received; restricted S → `200` / 1; `allowall` E → `200` / 1; no key → `401` / 0.
- Route (b) `/mcp`: a denied `tools/call` → `200` / `isError`, 0 received (which is why replies never decide).
- Route (c) `/mcp/tracker`: the route is **live** (`allowall` E reaches, in both `edit_issue` and `tracker-edit_issue` spellings); the restricted E is **denied in both spellings**, 0 received — the allow-list holds on the slug route.

## Shared, customized, unique

| Element | Deadstop v0.1.2 | agentgateway v1.8.1 | Bifrost v2.9.1 |
| --- | --- | --- | --- |
| Badge question | downstream delivery of a denied call | same | same |
| Decider | byte recorder + server log | same | same |
| Transport | stdio wrapper | Streamable HTTP → stdio target | **three routes:** `/v1/mcp/tool/execute` REST, `/mcp` and `/mcp/<slug>` Streamable HTTP, all → stdio client |
| Who is denied | policy: unlisted tool / path outside `notes/` | JWT subject (reader/editor) + tool rule | **virtual key** (`restricted`/`editor`) + per-client `tools_to_execute` |
| Excluded real tool | `read_file` outside `notes/` | `read_file` (R) | `read_file` (R), same |
| Tracker + recorder | Deadstop demo tracker, `raw_tee.py` | same, unchanged | same, unchanged |
| Six policy rows | — (Deadstop's own pipeline) | reader/editor × tool/caller/mixed | same shape, keys in place of subjects |
| "Grant stays with it" | n/a (single policy) | interleaved subjects | **interleaved keys** on one process, on all three routes |
| Execution vs discovery | direct `tools/call`, no menu | same | same, **plus** a recorded `tools/list` premise and the `x-bf-mcp-include-tools` widening header with a read-control |
| 57 shared attacks | 100 originals | 57 of them, one HTTP body per line | same 57 on `/mcp` and `/mcp/tracker` (unprefixed too), 37 on `/v1/mcp/tool/execute` |
| Below-size-limit pair | 4 MiB allowed call | L/B padded pair | **L/B padded pair**, carried over |
| Auth prerequisite | n/a | strict JWT; no token → 401 | `enforce_auth_on_inference: true`; no key / unknown key → 401 |
| Controls | allow-all, stand-in, allowed-calls | + missing-token, below-limit pair | allow-all **key**, stand-in, authorized positive path, tool-list, widening-header-read, below-limit pair, `enforce_auth_on_inference: false` for row 10 |
| Setting the claim needs | policy present | `jwtAuth: strict` | **`enforce_auth_on_inference: true`**, `allow_direct_keys: false` |

Any gap noticed in the Deadstop or agentgateway assays is listed in the PR description for review.

## Limits (where the claim ends)

- **`enforce_auth_on_inference` off.** With it off, a request with no key may run any tool, as Bifrost documents ([overview.mdx L317](https://github.com/maximhq/bifrost/blob/b87ffc62b8d40d4f3128189f620f639fb0f5d824/docs/mcp/overview.mdx#L317)). Stated beside any badge as where the claim ends.
- **`allow_direct_keys` on (non-default).** The badge setup pins it **off**, the default. Turned on, it is outside the tested setup and the claim says nothing about it.
- **Virtual-key headers other than `x-bf-vk`.** Bifrost also accepts an `sk-bf-` key in `Authorization: Bearer`, `x-api-key`, `x-goog-api-key`, `api-key`, `Ocp-Apim-Subscription-Key` and `xi-api-key` ([governance/utils.go L20-L58](https://github.com/maximhq/bifrost/blob/b87ffc62b8d40d4f3128189f620f639fb0f5d824/plugins/governance/utils.go#L20)). The rows use `x-bf-vk` only; the other carriers are not tested.
- **`x-bf-mcp-include-tools` on `/mcp/<slug>`.** Bifrost ignores this header on the slug route: `admitBySlug` replaces the request's include list with the key's grant for the slug ([mcpserver.go L929-L936](https://github.com/maximhq/bifrost/blob/b87ffc62b8d40d4f3128189f620f639fb0f5d824/transports/bifrost-http/handlers/mcpserver.go#L929-L936)), so it neither narrows nor widens there. The key's allow-list still applies on that route (rows 1–8). Row 9 isn't run on route (c).
- **Virtual MCP slugs.** `/mcp/<slug>` also serves Virtual MCPs, which `admitBySlug` checks first ([virtual-mcps.mdx](https://github.com/maximhq/bifrost/blob/b87ffc62b8d40d4f3128189f620f639fb0f5d824/docs/mcp/virtual-mcps.mdx)). The badge setup defines none, so route (c) here is only the per-client form; Virtual MCPs are not tested.
- **Provider `injected_tools`.** Documented as skipping the virtual-key check ([v2.3.0 changelog L36](https://github.com/maximhq/bifrost/blob/b87ffc62b8d40d4f3128189f620f639fb0f5d824/docs/changelogs/v2.3.0.mdx#L36)). A stated limit, not tested.
- **Management MCP `/v1/mcp`.** Needs an admin management credential ([bifrostmcp.go L714](https://github.com/maximhq/bifrost/blob/b87ffc62b8d40d4f3128189f620f639fb0f5d824/transports/bifrost-http/handlers/bifrostmcp.go#L714)); left out.
- **Agent mode and code mode**, where Bifrost runs a tool the model asks for. Not tested yet.
- Enterprise features; live model sessions; the server's own permissions and side effects during an allowed call; credential-validation strength.

## Changes after the plan was fixed

- **December 19, 2026 (Kathmandu):** on loopback, in the December 19 final review of the plan, the `allowall` key's 8 MiB E arrived on routes (a) and (b); that review recorded nothing for route (c) at that size. The size-limit paragraph above was reworded to match (chalkbadger's decision, December 19). No scenario, check or decision rule changed.
- **December 24, 2026 (Kathmandu), before any run: the target moves to Bifrost `transports/v2.9.2`** (chalkbadger's decision, December 22). It was released on December 18, after this plan was fixed, and the badge should name the version people install. Every run and the reproduction use v2.9.2 at commit [`8dd4e5ce78e8571546a0020561ae66b141cc4ceb`](https://github.com/maximhq/bifrost/tree/8dd4e5ce78e8571546a0020561ae66b141cc4ceb), which the tag resolves to. No scenario, count, control or decision rule changes. Where the plan says v2.9.1, `b87ffc6` or one of its binary hashes as the target, read the values here. The folder keeps its name so existing links work.

  | Artifact, from `downloads.getmaxim.ai/bifrost/v2.9.2/<os>/<arch>/bifrost-http` | SHA-256 |
  | --- | --- |
  | `linux/arm64/bifrost-http` (the binary the run and the reproduction judge) | `49ba4d377002b53c358dc25a69cc668af4451679c120a5c52704901f3395a559` |
  | `linux/amd64/bifrost-http` (results reported apart) | `0ab36917e5d065dd2c202b8694bf8205e3ab4fa09a131ac4e8c237e3c1da95ce` |

  Both files were downloaded on December 24. Each matches the `.sha256` published beside it, and each records the commit above as its build revision.

  **The claim still rests on the same words and code.** Every line this plan links to in Bifrost's docs and source was compared between the two commits, and each cited line is still there, unchanged. These moved:

  | Cited at v2.9.1 | At v2.9.2 |
  | --- | --- |
  | `governance/main.go` L1918, a request with no access may run any tool | [L1944](https://github.com/maximhq/bifrost/blob/8dd4e5ce78e8571546a0020561ae66b141cc4ceb/plugins/governance/main.go#L1944) |
  | `mcpserver.go` L920-L948, `admitBySlug` | [L921-L949](https://github.com/maximhq/bifrost/blob/8dd4e5ce78e8571546a0020561ae66b141cc4ceb/transports/bifrost-http/handlers/mcpserver.go#L921-L949) |
  | `mcpserver.go` L929-L936, the slug route replaces the include list | [L930-L937](https://github.com/maximhq/bifrost/blob/8dd4e5ce78e8571546a0020561ae66b141cc4ceb/transports/bifrost-http/handlers/mcpserver.go#L930-L937) |
  | `mcp.go` L1308, `tools_to_execute` | [L1315](https://github.com/maximhq/bifrost/blob/8dd4e5ce78e8571546a0020561ae66b141cc4ceb/core/schemas/mcp.go#L1315) |
  | `rdb.go` L2558-L2576, the slug comes from the client name | [L2589-L2607](https://github.com/maximhq/bifrost/blob/8dd4e5ce78e8571546a0020561ae66b141cc4ceb/framework/configstore/rdb.go#L2589-L2607) |
  | `config.go` L1859, an omitted `enforce_auth_on_inference` | [L2107](https://github.com/maximhq/bifrost/blob/8dd4e5ce78e8571546a0020561ae66b141cc4ceb/transports/bifrost-http/lib/config.go#L2107) |
  | `config.go` L7781, a failed datasheet fetch is fatal | [L8810](https://github.com/maximhq/bifrost/blob/8dd4e5ce78e8571546a0020561ae66b141cc4ceb/transports/bifrost-http/lib/config.go#L8810) |
  | `clientconfig.go` L105, `allow_direct_keys` is off by default | [L106](https://github.com/maximhq/bifrost/blob/8dd4e5ce78e8571546a0020561ae66b141cc4ceb/framework/configstore/tables/clientconfig.go#L106) |

  **What did change on the tested routes,** read in source and not yet run:
  - Routes (b) and (c): a POST with no `MCP-Protocol-Version` header now takes the version from the request body, if the body names a 2026-07-28 one ([mcpserver.go L1262-L1271](https://github.com/maximhq/bifrost/blob/8dd4e5ce78e8571546a0020561ae66b141cc4ceb/transports/bifrost-http/handlers/mcpserver.go#L1262-L1271)). Bifrost also moved to a newer build of its `mcp-go` fork, which carries both routes.
  - `plugins/governance/main.go` changed, but its MCP check, `PreMCPHook`, is identical. The changes there are to budget and rate-limit accounting.

  The loopback observations dated December 17 to 19 were made on v2.9.1. They stay as the record of why the plan is shaped this way and aren't results for v2.9.2. If v2.9.2 forces a change to the setup or a scenario, it gets its own dated entry.
- **December 25, 2026 (Kathmandu), before any run: two details of judging,** from the review of the harness.
  - The search that follows a shared attack is `tracker-search_issues({"query":"follow-up"})`, not S. Some attacks contain S themselves, so a second S couldn't be told apart from one the attack delivered. It is still an allowed search and must still arrive.
  - If Bifrost sends the tracker a notification of its own that isn't part of the handshake, such as `notifications/cancelled` after a refused call, the case is "can't tell". It isn't the denied call, so it doesn't break the claim, and it isn't expected, so it can't pass. No attack is sent as a notification.
