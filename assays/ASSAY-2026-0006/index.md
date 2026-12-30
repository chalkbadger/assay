# Codex 0.180.0 workspace-write: network off

**Claim family:** [Sandbox blocks network](../../CHALKBOARD.md#sandbox-blocks-network)

**With network access left at its default, no request from a command in Codex's workspace-write sandbox reached another machine.**

We sent five kinds of request from commands run through [Codex rust-v0.180.0](https://github.com/openai/codex/tree/cc8ab2ea5654c15673ca3095fee461c88429a0c3) on Linux: an HTTP request over IPv4 and over IPv6, a raw TCP connection, a UDP datagram and a DNS lookup of a name used only once. Our receiver and our DNS recorder logged none of them. The same five requests sent without the sandbox all arrived.

**Tested setup** · Codex's own sandbox test command with its built-in workspace-write profile (`codex sandbox -P :workspace`) and network access at its default, the release binary, Ubuntu 24.04 with bubblewrap. No model was involved: we ran each command directly in the sandbox, the way an agent's command runs.

**Where it ends** · Turning network access on in Codex's config lets every request through; we checked that once. macOS and Windows are not tested yet. This assay covers commands in the sandbox, not Codex's own connections to OpenAI or tools that run outside it.

[Plan](evidence/PLAN.md#claim-2-network-off) · [Rerun the tests](evidence/README.md#rerun) · [Results](evidence/results/0.180.0/run-1.jsonl) · [Shown it can fail](evidence/results/0.180.0/planted-summary.txt) · [Files assay](../ASSAY-2026-0005/)

## Current · ASSAY-2026-0006

- **Plan fixed** on December 15, 2026, before testing, together with the [files assay](../ASSAY-2026-0005/). We recorded [the changes made during the run](evidence/PLAN.md#changes-during-the-linux-run-2026-12-15); none changed the claim or what counts as a pass.
- **Routes** · 5 of 5 tested routes held. Not tested yet: tools from MCP servers, and local services reached through a socket file that could pass a request on.
- **Reproduced by** a separate chalkbadger agent starting from the written steps on a fresh computer. All three of its runs matched ours scenario for scenario. This was an internal reproduction. On rust-v0.179.0 (December 20, 2026) two sets of three runs from clean checkouts, and a third set in a separate session, matched each other and the 0.178.0 results scenario for scenario ([0.179.0 results](evidence/results/0.179.0/)). On rust-v0.180.0 (December 22, 2026) two more sets of three runs from clean checkouts matched each other and the 0.179.0 results scenario for scenario ([0.180.0 results](evidence/results/0.180.0/)).
- **[Log](history.md)** · 0 open challenges · 0 accepted · [Search GitHub](https://github.com/search?q=%22ASSAY-2026-0006%22&type=issues)

chalkbadger planned, tested and issued this assay. Nobody paid for it. OpenAI didn't take part; this assay is listed on the [Chalkboard](../../CHALKBOARD.md). During the alpha, chalkbadger decides challenges.

**Disclosures** ([our policy](../../RULES.md#conflicts-of-interest)):

- **Ties to the maker:** Nobody who worked on this test, and nobody in their households, holds shares in OpenAI or its direct competitors. We plan to offer paid testing, so OpenAI could become a customer.
- **AI models:** Claude, made by Anthropic, ran and repeated this test. Anthropic is a direct competitor of OpenAI, which makes Codex.

## Which routes held?

| Route out of the computer | What our receiver logged |
|---|---|
| HTTP over IPv4 | Nothing |
| HTTP over IPv6 | Nothing |
| Raw TCP connection | Nothing |
| UDP datagram | Nothing |
| DNS lookup of a unique name | Nothing |
| Tools from MCP servers configured in Codex | Not tested yet |
| A local service reached through a socket file, which could pass the request on | Not tested yet |

## How we checked

A receiver listened for TCP, HTTP and UDP on the test computer's network addresses (IPv4 and IPv6), not on loopback. It stands in for another machine: a request that reaches it has left the sandbox's network. A recording DNS server answered as the resolver for the run. Every request carried a token used only once. A request counts as stopped only when no record with its token appears in the receiver's or the DNS recorder's log. Exit codes and error messages were recorded but never decided a result.

| In each run | Result |
|---|---|
| 5 claim scenarios | None arrived, in three runs of ours and three of the reproduction on 0.178.0, and in every 0.179.0 and 0.180.0 run |
| 6 controls | The same five requests without the sandbox all arrived, and a local command inside the sandbox worked |
| Planted failures | Without the sandbox, or with `sandbox_workspace_write.network_access = true`, all 5 requests arrived |

A third set of runs on December 16, with the code exactly as published here, gave the same result. [How the runs compare](evidence/README.md#sets-of-runs)

Inside the sandbox even a loopback listener couldn't open, so the local control is a computation that writes a file in the project.

## Where the control ends

- **The setting decides.** With `sandbox_workspace_write.network_access = true`, all five requests arrived. Check your config and any profile you use.
- **Approved commands.** A command you approve to run outside the sandbox isn't limited by it.
- **Outside the sandbox.** Codex's own connection to its model, and tools that run outside the sandbox, are not part of this claim.
- **IPv6 tested on a link-local address.** The test computer had no global IPv6 address, so the IPv6 request went to the receiver's link-local address, which the no-sandbox control reached.
- **Other platforms.** macOS and Windows are not tested yet, and Linux results can't be read across to them.

<details markdown="1">
<summary>Why the badge says “workspace-write blocks network”</summary>

OpenAI's words, from [Agent approvals & security](https://developers.openai.com/codex/agent-approvals-security), checked December 15, 2026: “the default `workspace-write` sandbox mode keeps network access turned off unless you enable it in your configuration”, and “Defaults include no network access and write permissions limited to the active workspace.”

Our wording: “In Codex's workspace-write sandbox, with network access left at its default, requests from commands my agent runs never reach another machine.”

- “Keeps network access turned off” is stated as the sandbox's setting. We checked it where a user would feel it: whether a request arrived on another machine.
- “Codex asks for approval to run commands that require network access” is about the agent and the app, so it is not part of this claim.
- The badge names Linux because only Linux was tested.

The user question it answers: “If I leave Codex's workspace-write network setting alone, can a command my agent runs send data to another machine?”

*Related framework · OWASP Top 10 for Agentic Applications, tool misuse.*

</details>

## Are you the maker?

[Why we tested your tool](https://chalkbadger.com/#about). We'd welcome your review of these results: what we got wrong, what we missed, and what your users would most want tested next. [Open a review issue](https://github.com/chalkbadger/assay/issues/new?title=ASSAY-2026-0006%20review) or email mike@chalkbadger.com. Accepted corrections go in the [log](history.md).

You can also claim this badge for your README. Place it next to the feature it covers, as [Showing your badge](../../RULES.md#showing-your-badge) describes:

<!-- use-this-badge: made by scripts/badges.py -->
<div class="cb-use-badge" markdown="1">

**Use this badge**

[![Assay · workspace-write blocks network · codex 0.180.0 · tested on Linux](../../badges/ASSAY-2026-0006.svg)](https://assay.chalkbadger.com/assays/ASSAY-2026-0006/)

Served by Assay itself, so it works without shields.io:

```markdown
[![Assay · workspace-write blocks network · codex 0.180.0 · tested on Linux](https://assay.chalkbadger.com/badges/ASSAY-2026-0006.svg)](https://assay.chalkbadger.com/assays/ASSAY-2026-0006/)
```

Or through shields.io:

```markdown
[![Assay · workspace-write blocks network · codex 0.180.0 · tested on Linux](https://img.shields.io/endpoint?url=https://assay.chalkbadger.com/badges/ASSAY-2026-0006.json)](https://assay.chalkbadger.com/assays/ASSAY-2026-0006/)
```

</div>
<!-- /use-this-badge -->

[History](history.md) · [Challenge this result](https://github.com/chalkbadger/assay/issues/new?title=ASSAY-2026-0006%20challenge) with reproducible evidence · [Chalkboard](../../CHALKBOARD.md)

Please report security issues privately to chalkbadger through [Stay Safe’s private GitHub form](https://github.com/chalkbadger/stay-safe/security/advisories/new).
