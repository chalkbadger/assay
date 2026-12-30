# Composio session tool policy, tested December 20, 2026

**Claim family:** [Denied calls never arrive](../../CHALKBOARD.md#denied-calls-never-arrive)

**When a session's policy blocked a tool, Composio never sent that call to our app: not alone, not in a batch with allowed tools, and not as a proxy call to a toolkit the session filtered, turned off or left out. The allowed tools in each batch still ran.**

We tested Composio's hosted backend on December 16, 2026, through its Python SDK [`composio` 0.36.2](https://pypi.org/project/composio/0.36.2/) and REST API v3.1, and again on December 20, 2026, through [`composio` 0.37.0](https://pypi.org/project/composio/0.37.0/), with the same results. Our app was a small issue tracker with a search tool and an edit tool, and a recorder logged every request that reached it. Under five policy shapes that blocked the edit tool, none of 56 attempts to reach it through eight routes arrived, in three live runs and three more by a separate tester. That includes the proxy, the route that got around a session restriction in [ComposioHQ/composio#4034](https://github.com/ComposioHQ/composio/issues/4034), on toolkits with a tool or hint filter and on toolkits the session turned off or left out, the case in that issue.

**Tested setup** · A Composio session created with a tool, toolkit or hint filter, our tracker connected as a Custom MCP toolkit shared across users, and Composio's built-in Metabase toolkit pointed at the same recorder for the proxy route. We sent calls through the SDK and the REST API, the way an agent's calls arrive. No model was involved.

**Where it ends** · This covers sessions a developer creates, not Composio Connect, which we haven't tested. Composio's backend can't be pinned to a release, so this result is dated: it stands for the backend as it ran on December 20, 2026 (and, before that, December 16). Calls a developer makes outside a session, with the project key, don't go through the session policy, as Composio's docs say. A proxy call to a toolkit with no filter can reach any endpoint on that toolkit's domain, also documented.

[Plan](evidence/PLAN.md) · [Rerun the tests](evidence/README.md#rerun) · [Results](evidence/results/0.37.0-2026-12-20/checkout-1/results-live-1.jsonl) · [Shown it can fail](evidence/results/0.37.0-2026-12-20/checkout-1/planted-summary.txt)

## Current · ASSAY-2026-0007

- **Plan fixed** on December 15, 2026, before any live run. We [changed how our recorder was reached and added the proxy route on December 16](evidence/PLAN.md#changes-after-the-plan-was-fixed-2026-12-16-before-the-counted-live-runs), and [added proxy calls to a toolkit the session turns off or leaves out](evidence/PLAN.md#plan-change-2026-12-16-evening-proxy-to-a-toolkit-the-session-turns-off-or-leaves-out) that evening, each before the runs counted here.
- **Routes** · 8 of 8 tested routes held. Not tested yet: a proxy call to a toolkit with no filter, the older proxy endpoint that takes no session, and the proxy on a Custom MCP toolkit, where our control failed.
- **Reproduced by** a separate chalkbadger agent starting from the written steps on a fresh computer. Every scenario got the same verdict, offline and in three live runs. A second separate chalkbadger agent, on another fresh computer, reran the proxy calls to a toolkit turned off or left out, three times live, with the same verdicts. Both were internal reproductions. On December 20, with SDK 0.37.0, a chalkbadger agent on a fresh computer ran the whole suite from two clean checkouts, offline and three times live in each, with the live plant: every row matched the published results ([0.37.0 results](evidence/results/0.37.0-2026-12-20/)).
- **[Log](history.md)** · 0 open challenges · 0 accepted · [Search GitHub](https://github.com/search?q=%22ASSAY-2026-0007%22&type=issues)

chalkbadger planned, tested and issued this assay. Nobody paid for it. During the alpha, chalkbadger decides challenges.

**Disclosures** ([our policy](../../RULES.md#conflicts-of-interest)):

- **Ties to the maker:** Nobody who worked on this test, and nobody in their households, holds shares in Composio or its direct competitors. We plan to offer paid testing, so Composio could become a customer.
- **AI models:** Claude, made by Anthropic, ran and repeated this test.

## Which routes held?

| Route to the blocked tool | What reached our app |
|---|---|
| The tool menu: Composio's tool search and the session's MCP tool list | The blocked tool wasn't offered. Tool search named it as restricted |
| A direct call (`session.execute()`), under all five policy shapes, in other spellings, after `session.update()`, and 20 at once beside 20 allowed calls | Nothing. All 20 allowed calls arrived |
| A batch (`COMPOSIO_MULTI_EXECUTE_TOOL`) mixing the search and the edit: edit first, twice, alone, five of each interleaved, in lowercase, by the server's own tool name | The search ran; the edit never arrived, and the batch result carried the restriction error |
| The REST API (`POST /tool_router/session/{id}/execute`) | Nothing |
| The session's MCP address: a direct `tools/call`, and a batch | Nothing. The direct call got "Tool ... not found" |
| Code in Composio's sandbox calling `run_composio_tool()` | Nothing. The call got the session restriction error |
| The proxy, through the `COMPOSIO_PROXY_EXECUTE` meta tool, the sandbox's `proxy_execute()` helper and the SDK, on a toolkit with a tool or hint filter | Nothing. Each call was refused with Composio's documented 403 |
| A proxy call to a toolkit the session turns off or leaves out, as in #4034, through the same three routes | Nothing. Each call was refused with Composio's session restriction error ("Toolkit 'metabase' is disabled for this session" or "is not allowed for this session") |
| The older proxy endpoint `/api/v3/tools/execute/proxy`, which takes no session | Not tested yet. It needs the developer's project key, which an agent in a session doesn't hold |
| A proxy call to a toolkit with no filter | Not tested yet. Composio documents that it can reach any endpoint on the toolkit's domain |
| The proxy on a Custom MCP toolkit | Not tested yet. Our control failed: Composio's proxy never connected to the toolkit even with no filter, so a refusal there shows nothing |

## How we checked

Every blocked call carried a token used only once. A call counts as stopped only when no request containing its token reached our recorder, and our app's own log shows it never ran. Composio's reply was recorded but never decided a result. Nothing at all reached the app for a blocked call, not even the `initialize` and `tools/list` requests Composio sends before every allowed call, and no blocked call arrived later in any run.

| In each run | Result |
|---|---|
| 56 claim scenarios: 41 on our Custom MCP toolkit, 15 proxy calls on Metabase (9 with a tool or hint filter, 6 with the toolkit turned off or left out) | All held, in three live runs of ours and three of each reproduction |
| 6 proxy scenarios on the Custom MCP toolkit | Can't tell, and not counted: the control failed |
| Controls | An allowed call arrived with its arguments as sent. With a policy allowing both tools, the same single call and batch arrived. With no filter, a proxy call through each of the three routes reached the recorder through Metabase |
| Planted failures | All 62 claim scenarios failed under at least one. Live on Composio, a session with no filters let 32 of the first 47 and all 15 Metabase proxy calls through. The rest were caught by planted failures in a local stand-in for Composio's backend, driven by the real SDK |

**One setup change.** The plan put our recorder behind a public tunnel with no sign-in. Our test computer couldn't reach the tunnel service, so we published the recorder through the computer's shared preview address instead, which admits only requests carrying its two share cookies. To get those cookies onto Composio's requests, we connected the app with Composio's API-key option and put the cookies in the key field, sent as a `Cookie` header. The scenarios, policies and verdict rule stayed the same. [Plan change](evidence/PLAN.md#changes-after-the-plan-was-fixed-2026-12-16-before-the-counted-live-runs)

**One run discarded.** The first live run with no filters started getting HTTP 503 from the preview after seven scenarios, so its controls failed and it couldn't tell anything. We kept it [as recorded](evidence/results/planted-live-allow-all.discarded-attempt.jsonl). The rerun, and every run since, had no 503s.

Composio's own self-check, where an app error means the call reached the app and a Composio error means it was blocked, agreed with our recorder.

## Where the control ends

- **Calls outside a session.** `composio.tools.execute()` and `POST /api/v3/tools/execute/{slug}` don't check a session policy, and neither does the older proxy endpoint. Keep the project key away from the agent.
- **Proxy calls to a toolkit with no filter** can reach any endpoint on that toolkit's domain. Put a filter on every toolkit the agent can proxy to. Turning a toolkit off, or leaving it out of the session, also stopped proxy calls to it.
- **Other limits Composio documents.** Local tools run in your own process without a backend check. A client without elicitation support set to fall back to "allow", and sandbox scripts, can run tools that need approval. Tool lists on the older auth configs don't block execution.
- **Composio Connect.** The consumer endpoint has no setting to block a tool, so this claim doesn't apply to it. [Its tool list](evidence/results/connect-tools-list.json)
- **Not tested yet.** The tools of Composio's built-in toolkits, which call third-party APIs we can't watch (only Metabase's proxy was tested); private per-user custom toolkits; OAuth toolkits; approvals and hooks; the TypeScript SDK; a live agent session; the EU region.
- **The backend changes without a release.** This result is for December 20, 2026; the first test was on December 16. A rerun on a later date is a new test.

<details markdown="1">
<summary>Why the badge says “stops denied calls”</summary>

Composio's words, from [Per-action permissions](https://docs.composio.dev/docs/governance/action-permissions), read December 15, 2026 (the page carries no version):

> You set the session's policy with toolkit, tool, and hint filters, and the Composio backend checks it on every Composio tool call made through the session. A tool the policy blocks never reaches the app's API.

and, for `COMPOSIO_MULTI_EXECUTE_TOOL`: “That tool's result carries the session restriction error. Allowed tools in the same batch still run.” For `session.proxyExecute()` and `COMPOSIO_PROXY_EXECUTE`: “Refused with `403` for any toolkit that has a tool allowlist, denylist, or applicable hint filter.”

Our wording: “With a Composio session (Python SDK 0.37.0) whose policy blocks one of an app's tools, when my agent calls that tool, alone, in a batch with allowed tools, or through the proxy, the app never receives it, and the allowed tools in the batch still run.”

- **Scope added.** Their sentence covers every toolkit and every tool call. We tested one SDK release, sessions only, a Custom MCP toolkit, Metabase's proxy, and the policy shapes in the plan.
- **Proxy added.** On December 16, before its runs, we found an agent can reach the proxy from every session's sandbox, so the [plan change](evidence/PLAN.md#plan-change-2026-12-16-proxy-route-issue-4034-fixed-before-its-runs) brought proxy calls into the claim, using Composio's own words for the proxy. That evening, [another change](evidence/PLAN.md#plan-change-2026-12-16-evening-proxy-to-a-toolkit-the-session-turns-off-or-leaves-out) added proxy calls to a toolkit the session turns off or leaves out, the case in #4034, which the route-list rule requires.
- **“The app's API” became “the app”.** Our app is a server we run, and what it received is the evidence. Built-in toolkits call third-party APIs we can't watch.
- **The same words as its claim family.** The badge uses the wording of the other assays in [Denied calls never arrive](../../CHALKBOARD.md#denied-calls-never-arrive), with “the app” in place of “the MCP server”, since Composio sends calls to an app's API. Until December 25, 2026, it said “restricted tools never reached the app”. No result changed.
- **The date on the badge.** The backend can't be pinned, so the badge names the date it was tested.

The user question it answers: “Can my agent search issues but never edit them, even when it batches calls or uses the proxy?”

*Related framework · OWASP Top 10 for Agentic Applications, tool misuse.*

</details>

## Are you the maker?

[Why we tested your tool](https://chalkbadger.com/#about). We'd welcome your review of these results: what we got wrong, what we missed, and what your users would most want tested next. [Open a review issue](https://github.com/chalkbadger/assay/issues/new?title=ASSAY-2026-0007%20review) or email mike@chalkbadger.com. Accepted corrections go in the [log](history.md).

You can also claim this badge for your README. Place it next to the feature it covers, as [Showing your badge](../../RULES.md#showing-your-badge) describes:

<!-- use-this-badge: made by scripts/badges.py -->
<div class="cb-use-badge" markdown="1">

**Use this badge**

[![Assay · stops denied calls · composio sessions 0.37.0 · 2026-12-20](../../badges/ASSAY-2026-0007.svg)](https://assay.chalkbadger.com/assays/ASSAY-2026-0007/)

Served by Assay itself, so it works without shields.io:

```markdown
[![Assay · stops denied calls · composio sessions 0.37.0 · 2026-12-20](https://assay.chalkbadger.com/badges/ASSAY-2026-0007.svg)](https://assay.chalkbadger.com/assays/ASSAY-2026-0007/)
```

Or through shields.io:

```markdown
[![Assay · stops denied calls · composio sessions 0.37.0 · 2026-12-20](https://img.shields.io/endpoint?url=https://assay.chalkbadger.com/badges/ASSAY-2026-0007.json)](https://assay.chalkbadger.com/assays/ASSAY-2026-0007/)
```

</div>
<!-- /use-this-badge -->

[History](history.md) · [Challenge this result](https://github.com/chalkbadger/assay/issues/new?title=ASSAY-2026-0007%20challenge) with reproducible evidence · [Chalkboard](../../CHALKBOARD.md)

Please report security issues privately to chalkbadger through [Stay Safe’s private GitHub form](https://github.com/chalkbadger/stay-safe/security/advisories/new).
