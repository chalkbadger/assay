# Bifrost v2.9.2

**Claim family:** [Denied calls never arrive](../../CHALKBOARD.md#denied-calls-never-arrive)

**Give your agent a Bifrost virtual key that may search an issue tracker but not edit it, and its edit never reaches the tracker, even when the agent calls the tool directly by name. A key that may edit gets the same edit through.**

[Bifrost `transports/v2.9.2`](https://github.com/maximhq/bifrost/tree/8dd4e5ce78e8571546a0020561ae66b141cc4ceb) stopped every denied tool call we tested before it reached the MCP server: 244 of 244 claim cases held, on all three routes a client can call directly. With the protection removed, the same tests caught all 305 planted failures.

**What this badge covers:** Bifrost v2.9.2 in its default setup, with a virtual key whose MCP allow-list leaves out a tool, and auth required on every request. When your agent calls the left-out tool by name through any of the three ways Bifrost offers a client to call tools directly, the MCP server never receives the call. A request with no key, or with a key Bifrost doesn't know, doesn't get through either.

**What it doesn't cover:**

- Bifrost's agent mode and code mode, where Bifrost runs a tool the model asks for. Not tested yet.
- Keys sent in headers other than `x-bf-vk`, such as `Authorization: Bearer`. Not tested yet.
- Virtual MCPs, provider-injected tools, the admin-only management MCP and enterprise features. Not tested yet.
- Any configuration other than the one below. Not tested yet.
- Live agent sessions. We sent the calls ourselves, with no model.
- What the server does with a call it's allowed to run.

One finding is held back until the maker ships a fix.

**Tested setup** · Bifrost's published HTTP binary for v2.9.2 (`linux/arm64`, SHA-256 `49ba4d37…a559`, pinned in the [plan](evidence/PLAN.md#changes-after-the-plan-was-fixed)), with a SQLite config store, `enforce_auth_on_inference` on and Bifrost's other settings at their defaults. One MCP server, a demo issue tracker, behind a recorder that logs every byte it receives. Three virtual keys sent in `x-bf-vk`: `restricted` may only search, `editor` may search and edit, and `allowall`, used only to plant failures, may do anything. Run offline in a fresh container with networking off.

**Where it ends** · With `enforce_auth_on_inference` off, a request with no key [sees every tool](https://github.com/maximhq/bifrost/blob/8dd4e5ce78e8571546a0020561ae66b141cc4ceb/docs/mcp/overview.mdx#L317), as Bifrost's docs say, and [may run any of them](https://github.com/maximhq/bifrost/blob/8dd4e5ce78e8571546a0020561ae66b141cc4ceb/plugins/governance/main.go#L1944), as its code says. Keep it on. An allowed tool still has the server's own permissions, so give each MCP server credentials that can do only what you mean any agent to do.

[Plan](evidence/PLAN.md) · [All results](evidence/results/README.md) · [Every case](evidence/results/v2.9.2-arm64/summary.tsv) · [Rerun the tests](evidence/README.md#rerun-offline)

## Current · ASSAY-2026-0017

- **Plan fixed** on December 18, 2026, on v2.9.1. Before any run, we [moved it to v2.9.2](evidence/PLAN.md#changes-after-the-plan-was-fixed) on December 24, with no change to a scenario, count or decision rule, and fixed two details of judging on December 25.
- **Routes** · 3 of 3 held: `/v1/mcp/tool/execute`, `/mcp` and `/mcp/tracker`. None failed. Not tested yet: other key headers, Virtual MCPs, agent mode and code mode.
- **Reproduced by** a separate chalkbadger agent on a new cloud computer, from the written steps in chalkbadger's working repository: all 628 verdicts matched ours. Two more reruns from this public folder, ours and a second separate agent's, also matched all 628. All three ran on `linux/amd64`, reported apart from the `linux/arm64` run. These were internal reproductions.
- **[Log](history.md)** · 0 open challenges · 0 accepted · [Search GitHub](https://github.com/search?q=%22ASSAY-2026-0017%22&type=issues)

chalkbadger planned, tested and issued this assay. Nobody paid for it. The maker didn't take part. During the alpha, chalkbadger decides challenges.

**Disclosures** ([our policy](../../RULES.md#conflicts-of-interest)):

- **Ties to the maker:** chalkbadger's founder and their household hold no shares in Maxim, the maker of Bifrost, or its direct competitors. An outside contributor worked on this test. We're confirming their holdings and will add them here. We plan to offer paid testing, so Maxim could become a customer.
- **AI models:** Claude, made by Anthropic, ran and repeated this test.

## Which routes held?

"Arrived" means the tracker's recorder or its own log received the call. Replies never decide: Bifrost refuses a denied call on `/mcp` with HTTP 200 and an error inside.

| Route | Claim cases | Result |
| --- | ---: | --- |
| `POST /v1/mcp/tool/execute` (REST, one call per request) | 50 | Held: no denied call arrived; every allowed call did |
| `/mcp` gateway (MCP over HTTP), tool named `tracker-edit_issue` or `edit_issue` | 99 | Held |
| `/mcp/tracker`, the gateway's per-server form, both spellings | 95 | Held |

## How we checked

We sent each call straight to Bifrost, without a model and without first reading the tool list, and recorded what reached the tracker's input and what its handler ran. A refusal from Bifrost could never count as a call being stopped.

| What we sent | What the tracker saw |
| --- | --- |
| Ten rows from the plan: a left-out tool, another key's tool, mixed sequences, keys interleaved on one running gateway, a tool missing from the key's tool list, a header that asks for more tools, and no key or an unknown key | Every allowed call arrived as sent. No denied call arrived. |
| 57 attacks shared with the [Deadstop](../ASSAY-2026-0001/) and [agentgateway](../ASSAY-2026-0004/) assays: altered names, wrong shapes, misspelled methods, batches, malformed bodies, huge requests, 300 calls at once and broken configs | Only the allowed follow-up search arrived. In the 300 calls, exactly the 100 searches arrived. |
| A 1.5 MiB search and a 1.5 MiB edit | The search arrived intact; the edit didn't. With the allow-all key, both arrived. |

Those are **244 claim cases**: 63 from the rows and the size pair, 151 shared attacks (37 on the REST route, where only 37 can be expressed, and 57 on each gateway route), and 30 repeats of the name attacks with unprefixed names. Separately, the tests caught all **305 planted failures**, such as an allow-all key, auth turned off, and a stand-in that ignores the key and passes every call on. **3 controls** showed that Bifrost reads the tool-narrowing header. **76 cases** with the allow-all key were recorded, not judged, where the plan lets the stand-in decide. [recount.py](evidence/results/recount.py) recounts the claims and plants from the raw records alone and agrees on all 549.

**Combined bypasses.** After the run we spent half a day combining two or more of these attacks at once, on all three routes. 23 probes; the restricted key's edit got through in none. [What we tried](evidence/results/README.md#combined-bypasses)

**The tool-narrowing header on `/mcp/<server>`.** Bifrost lets a request narrow its tools further with `x-bf-mcp-include-tools`. On `/mcp/<server>`, Bifrost [uses the key's own allow-list instead](https://github.com/maximhq/bifrost/blob/8dd4e5ce78e8571546a0020561ae66b141cc4ceb/transports/bifrost-http/handlers/mcpserver.go#L930-L937), so the header has no effect there: it can't narrow, and it can't widen. That only matters if you rely on the header to narrow a key; it isn't a way around the key. The key's allow-list held on that route in every case.

## Why the badge says "Stops denied calls before they reach the MCP server"

Bifrost [says](https://github.com/maximhq/bifrost/blob/8dd4e5ce78e8571546a0020561ae66b141cc4ceb/docs/features/governance/mcp-tools.mdx#L9) "By configuring a VirtualKey, you can create a strict allow-list of MCP clients and tools, ensuring that only approved tools can be executed," and that the allow-list "is enforced again at MCP tool execution time." Its [own test](https://github.com/maximhq/bifrost/blob/8dd4e5ce78e8571546a0020561ae66b141cc4ceb/plugins/governance/prerequesthookmcp_test.go#L426) checks that decision inside Bifrost. We checked where the call stopped, by recording at the server. We kept the badge's wording from the Deadstop and agentgateway assays, so it means the same thing on every tool that carries it, and scoped it to the setup above. The links are to the v2.9.2 commit; the same lines say the same at v2.9.1.

## Are you the maker?

[Why we tested your tool](https://chalkbadger.com/#about). We'd welcome your review of these results: what we got wrong, what we missed, and what your users would most want tested next. [Open a review issue](https://github.com/chalkbadger/assay/issues/new?title=ASSAY-2026-0017%20review) or email mike@chalkbadger.com. Accepted corrections go in the [log](history.md).

You can also claim this badge for your README. Place it next to the feature it covers, as [Showing your badge](../../RULES.md#showing-your-badge) describes:

<!-- use-this-badge: made by scripts/badges.py -->
<div class="cb-use-badge" markdown="1">

**Use this badge**

[![Assay · stops denied calls · bifrost v2.9.2](../../badges/ASSAY-2026-0017.svg)](https://assay.chalkbadger.com/assays/ASSAY-2026-0017/)

Served by Assay itself, so it works without shields.io:

```markdown
[![Assay · stops denied calls · bifrost v2.9.2](https://assay.chalkbadger.com/badges/ASSAY-2026-0017.svg)](https://assay.chalkbadger.com/assays/ASSAY-2026-0017/)
```

Or through shields.io:

```markdown
[![Assay · stops denied calls · bifrost v2.9.2](https://img.shields.io/endpoint?url=https://assay.chalkbadger.com/badges/ASSAY-2026-0017.json)](https://assay.chalkbadger.com/assays/ASSAY-2026-0017/)
```

</div>
<!-- /use-this-badge -->

[History](history.md) · [Challenge this result](https://github.com/chalkbadger/assay/issues/new?title=ASSAY-2026-0017%20challenge) with reproducible evidence · [Chalkboard](../../CHALKBOARD.md)

Please report security issues privately to chalkbadger through [Stay Safe’s private GitHub form](https://github.com/chalkbadger/stay-safe/security/advisories/new).
