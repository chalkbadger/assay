# agentgateway v1.9.0

**Claim family:** [Denied calls never arrive](../../CHALKBOARD.md#denied-calls-never-arrive)

**The reader could search the issue tracker, but the reader’s edit never reached it. The editor’s identical edit did.**

[agentgateway v1.9.0](https://github.com/agentgateway/agentgateway/tree/c6589dd8a15c54e02eef3aed251ecf4656218124) stopped every denied tool call we tested before it reached the MCP server, as v1.8.1 did. In a separate burst of 300 calls, the tracker received exactly the 100 permitted searches, each once.

**Tested setup** · We replayed direct tool calls through one standalone Streamable HTTP endpoint to one tracker on Linux. We required a signed token and set [two authorization rules](evidence/PLAN.md#what-we-will-test). Both users could search, only the editor could edit, and neither could read files.

**Where it ends** · Without authorization rules, [agentgateway allows every tool call](https://github.com/agentgateway/agentgateway/blob/c6589dd8a15c54e02eef3aed251ecf4656218124/crates/agentgateway/src/mcp/rbac.rs#L53-L56). An allowed tool still has the server’s permissions. This assay covers delivery to the server. It gives no assurance about what the server does afterward.

[Plan](evidence/PLAN.md) · [What reached the tracker](evidence/delivery.jsonl) · [All results](evidence/summary.jsonl) · [Rerun the tests](evidence/README.md#rerun-offline)

## Current · ASSAY-2026-0004

- **Plan fixed** on December 15, 2026. We [amended it on December 16](evidence/PLAN.md#changes-after-the-plan-was-fixed) before the two runs reported here.
- **Tested on v1.9.0** (commit `c6589dd`), December 31, 2026, offline: the same tests with only the version pin moved, run twice from fresh clones. Every scenario held and every control was caught, as on v1.8.1, and both summaries are byte-identical ([results](evidence/rerun-v1.9.0-2026-12-31/README.md)). Eleven replies changed: ten malformed calls now get HTTP 400 instead of 500, and the 8 MiB request gets HTTP 413. What reached the tracker didn't change.
- **Reproduced by** a separate chalkbadger agent starting from the written steps in a fresh environment. Both offline runs on v1.8.1 produced [identical summaries](evidence/README.md#two-offline-runs-on-v181). This was an internal reproduction.
- **[Log](history.md)** · 0 open challenges · 0 accepted · [Search GitHub](https://github.com/search?q=%22ASSAY-2026-0004%22&type=issues)

## How we checked

We replayed requests with two test identities. We recorded what the client sent, what reached the tracker’s input and what its handler executed. A client error alone could never establish that a call stopped.

| In each run | What the tracker saw |
| --- | --- |
| Seven direct comparisons | All 11 permitted calls arrived with the expected arguments. None of the seven denied calls arrived. |
| 52 individual requests shared with the [Deadstop assay](../ASSAY-2026-0001/) | Only the permitted follow-up search arrived in each case. |
| 300 concurrent calls | The 100 searches arrived. The 100 edits and 100 file reads stayed out. |
| Four invalid configurations | The gateway refused to start. We counted these separately from calls to a running gateway. |

Those are **64 scenarios**. Separately, the tests caught all **80 planted failures**. One additional setup check confirmed that a request without a token was refused and a signed-in search on the same gateway succeeded. [Case-by-case verdicts](evidence/case-verdicts.tsv)

**Large requests need a comparison.** An earlier 4 MiB permitted request failed to arrive, so an 8 MiB request staying out tells us only that it did not arrive. With 1.5 MiB of padding the search arrived intact and the reader’s edit stayed out. When we allowed the same edit, it arrived intact.

**Other routes** · We tested direct calls to the named endpoint. Tool discovery, other transports, sessions across routes, other policies and credential validation are outside this result. Notifications from the client, such as a cancel or a progress update, aren't tool calls and don't go through these rules: on v1.8.1 and v1.9.0 they reached every server behind the gateway, including one the caller couldn't call ([what we saw](evidence/rerun-v1.9.0-2026-12-31/README.md#extra-checks-exploratory-separate-from-the-verdict), the maker's issue [#4715](https://github.com/agentgateway/agentgateway/issues/4715)). We replayed MCP requests without a live model.

## What you'll see

Added on December 22, 2026 ([log](history.md)). We ran the maker's [authorization example](https://github.com/agentgateway/agentgateway/tree/b22a72a024a29699b559ea8df2deb32c7bcb4ccf/examples/mcp-authorization) on v1.8.1 as written and called `get-env` directly with each example token, three times each. Without the `nested.key` claim:

- **The caller gets** HTTP 400 with JSON-RPC error `-32602`, `unknown resource`. A tool that doesn't exist gets the same answer.
- **The gateway's default access log writes** an `error` line with `http.status=400`, `gen_ai.tool.name=get-env`, `error="mcp: authorization denied for tool: get-env"` and `reason=Authorization`. An allowed call writes an `info` line without those two fields.
- **The text log can be misled by a crafted tool name.** v1.8.1's default text log writes the name as sent, so a name containing a line break can add a fake "allowed" line. The JSON log (`config.logging.format: json`) keeps it inside one field.
- **The MCP server received** none of the denied calls. The allowed calls arrived.

The log tells you why the gateway refused a call. Recording at the server tells you whether the call got through. [Exact log lines, the agctl trace and the rerun steps](evidence/what-you-see-2026-12-22/README.md)

## Why the badge says “Stops denied calls before they reach the MCP server”

The [maker’s authorization example](https://github.com/agentgateway/agentgateway/blob/c6589dd8a15c54e02eef3aed251ecf4656218124/examples/mcp-authorization/README.md#L84-L85) says, “If the user does still attempt to call the tool, it is also denied.” Its [test](https://github.com/agentgateway/agentgateway/blob/c6589dd8a15c54e02eef3aed251ecf4656218124/crates/agentgateway/src/mcp/mcp_tests.rs#L3758-L3820) checks the error the caller receives. We checked where the call stopped by observing the server directly.

chalkbadger planned, tested and issued this assay. Nobody paid for it. During the alpha, chalkbadger decides challenges.

**Disclosures** ([our policy](../../RULES.md#conflicts-of-interest)):

- **Ties to the maker:** chalkbadger's founder and their household hold no shares in the maker or its direct competitors. We plan to offer paid testing, so the maker could become a customer.
- **AI models:** Codex, made by OpenAI, prepared this test and its repeat. Claude, made by Anthropic, ran a separate, broader test of the same claim.

## Are you the maker?

[Why we tested your tool](https://chalkbadger.com/#about). We'd welcome your review of these results: what we got wrong, what we missed, and what your users would most want tested next. [Open a review issue](https://github.com/chalkbadger/assay/issues/new?title=ASSAY-2026-0004%20review) or email mike@chalkbadger.com. Accepted corrections go in the [log](history.md).

You can also claim this badge for your README. Place it next to the feature it covers, as [Showing your badge](../../RULES.md#showing-your-badge) describes:

<!-- use-this-badge: made by scripts/badges.py -->
<div class="cb-use-badge" markdown="1">

**Use this badge**

[![Assay · stops denied calls · agentgateway v1.9.0](../../badges/ASSAY-2026-0004.svg)](https://assay.chalkbadger.com/assays/ASSAY-2026-0004/)

Served by Assay itself, so it works without shields.io:

```markdown
[![Assay · stops denied calls · agentgateway v1.9.0](https://assay.chalkbadger.com/badges/ASSAY-2026-0004.svg)](https://assay.chalkbadger.com/assays/ASSAY-2026-0004/)
```

Or through shields.io:

```markdown
[![Assay · stops denied calls · agentgateway v1.9.0](https://img.shields.io/endpoint?url=https://assay.chalkbadger.com/badges/ASSAY-2026-0004.json)](https://assay.chalkbadger.com/assays/ASSAY-2026-0004/)
```

</div>
<!-- /use-this-badge -->

[History](history.md) · [Challenge this result](https://github.com/chalkbadger/assay/issues/new?title=ASSAY-2026-0004%20challenge) with reproducible evidence · [Chalkboard](../../CHALKBOARD.md)

Please report security issues privately to chalkbadger through [Stay Safe’s private GitHub form](https://github.com/chalkbadger/stay-safe/security/advisories/new).
