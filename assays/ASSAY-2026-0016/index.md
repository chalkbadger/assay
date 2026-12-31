# Langfuse 4.106.0: a typed word allows only matching tools

**Claim family:** [Denied calls never arrive](../../CHALKBOARD.md#denied-calls-never-arrive)

**In Langfuse 4.106.0's MCP access policies, type a word such as `search` into Tools, and your agent can call only tools with that word in their name. On a server called `elasticsearch`, `search` runs and `drop_cluster` is refused before it reaches the server. This holds on plain servers and on virtual servers, whether you press Enter or click away. On 4.103.0, pressing Enter saved the whole `elasticsearch` server, and `drop_cluster` ran.**

**What it doesn't cover:**

- Policies assigned to groups or users. We assigned every policy to a gateway key.
- Words typed with a leading `-` (to exclude tools), and words other than `search`.
- Langfuse Cloud, OAuth or per-user credentials, and the older 2025-11-25 MCP session protocol.
- Long-running calls (MCP tasks), where an agent collects the result later. We haven't tested those.
- What a tool does once it's allowed. A tool named `search` on a real server can still change data.

**Why we ran it.** Langfuse's AI Gateway puts MCP servers behind access policies, and its form says: "Without a server, e.g. search, only tool names are matched." On 4.103.0 we [found](https://github.com/langfuse/langfuse/issues/22830) two ways a typed word still let other tools through: pressing Enter saved a whole server, and virtual servers matched the word against the source server's name. We wanted to know whether the fixed release closes both.

We ran Langfuse self-hosted with its published images and a recording MCP server that logs every call it receives. With a policy made by typing `search`, we called every tool directly and listed tools, on three plain servers and one virtual server, 3 times from an empty database. We also made the policy in the real web form in a browser. On 4.104.0, 4.105.0 and 4.106.0, no tool without `search` in its name reached the recording server, in any run. On 4.103.0, the same steps let `drop_cluster` through after Enter, and through the virtual server.

**Tested setup** · Langfuse 4.106.0 self-hosted with its own `docker-compose.yml` (web, worker and AI Gateway images below), on Linux. Policies assigned to gateway keys, MCP protocol 2026-07-28, no license. 4.104.0 (the first release with the fix) and 4.105.0 were tested the same way and gave the same results.

**Where it ends** · The badge covers what a typed word lets through. A tool whose name contains the word is allowed on every server, so `search` also allows a `search_and_delete` tool if a server offers one. Check the tool list the form shows before you save, and give each MCP server credentials that can do only what you mean the agent to do. Policies saved before 4.104.0 aren't changed, but #22832 changed what some of them match: `*search*` now checks tool names only.

[Plan](evidence/PLAN.md) · [Rerun the tests](evidence/README.md#rerun) · [Results](evidence/README.md#what-the-results-show) · [Independent reproduction](evidence/reproduction-2026-12-25/comparison.md) · [Shown it can fail](#shown-it-can-fail) · [Reproduction steps on #61](https://github.com/chalkbadger/assay/issues/61#issuecomment-8068256162)

## Current · ASSAY-2026-0016

- **Plan fixed** on December 22, 2026, when our 4.103.0 check and its scripts were published on [#61](https://github.com/chalkbadger/assay/issues/61), before the fix was written. [The plan](evidence/PLAN.md) lists the changes for the rerun, posted before the 3-run sets.
- **Routes** · 7 of 7 held on 4.104.0, 4.105.0 and 4.106.0. None failed; none are untested. Each ran 3 times from an empty database; on 4.106.0, in two separate sets of 3.
- **Reproduced by** a separate chalkbadger agent on a fresh computer, from the steps posted on #61, before seeing our results: every case on 4.105.0 and 4.103.0 matched ours in all 3 runs. On 4.104.0 one run's Enter saved `*:*search*` where ours saved `bundle:search`; nothing outside the word got through in any run. This was an internal reproduction, on December 25; 4.106.0 hasn't been reproduced separately.
- **[Log](history.md)** · 0 open challenges · 0 accepted · [Search GitHub](https://github.com/search?q=%22ASSAY-2026-0016%22&type=issues)

chalkbadger planned, tested and issued this assay. Nobody paid for it. The maker didn't take part; this assay is listed on the [Chalkboard](../../CHALKBOARD.md). During the alpha, chalkbadger decides challenges.

**Disclosures** ([our policy](../../RULES.md#conflicts-of-interest)):

- **Ties to the maker:** chalkbadger's founder and their household hold no shares in Langfuse or its direct competitors. We plan to offer paid testing, so Langfuse could become a customer.
- **AI models:** Claude, made by Anthropic, ran and repeated this test.

## Which routes held?

Policy made by typing `search`. "Arrived" means the recording server received the call.

| Route | 4.104.0, 4.105.0 and 4.106.0 (every run) | 4.103.0 (every run) |
|---|---|---|
| Plain server, tool called directly | Held: `elasticsearch:drop_cluster` and `search-service:delete_index` refused, nothing arrived; `search` and `search_docs` arrived | Held |
| Plain server, tool list | Held: lists only `search` and `search_docs` | Held |
| Virtual server, tool called directly | Held: `elasticsearch__drop_cluster` and `search-service__delete_index` refused, nothing arrived; `elasticsearch__search` and `search-service__search_docs` arrived | **Failed**: both arrived |
| Virtual server, tool list | Held: lists only the two `search` tools | **Failed**: lists all four |
| Web form, press Enter | Held: saved `bundle:search`, only the virtual server's tool named exactly `search` (once `*:*search*` in the reproduction); `drop_cluster` refused (see below) | **Failed**: saved `elasticsearch:*`; `drop_cluster` arrived |
| Web form, click away | Held: saved `*:*search*`; `drop_cluster` refused | Held on plain servers; through the virtual server, `delete_index` arrived |
| Tool name in other letter case, with spaces or tabs, empty, missing, or sent twice | Held: all refused before the server | Held |

### Pressing Enter saves fewer tools than the word

On 4.104.0, 4.105.0 and 4.106.0, typing `search` and pressing Enter saved `bundle:search` in all 12 of our runs, and in 5 of the reproduction's 6 (4.104.0 and 4.105.0): only the tool named exactly `search` on the virtual server. `elasticsearch:search` was then refused too. The form showed `bundle:search` as the entry before saving, so you see it before you save.

In the reproduction's other run, and in one manual try, Enter saved `*:*search*`. Either way, nothing outside the word got through. Why Enter picks the single tool is a usability point outside the claim, sent to Langfuse separately.

### Shown it can fail

The same scripts, cases and machine caught each failure when it was there:

| Control | Result |
|---|---|
| 4.103.0, Enter after typing `search` | Saved `elasticsearch:*`; `elasticsearch:drop_cluster` arrived in every run, December 25 and 27 |
| 4.103.0, virtual server under `*:*search*` | `elasticsearch__drop_cluster` and `search-service__delete_index` arrived in every run, December 25 and 27 |
| Policy `*` (allow all), every release | Every call arrived, on every server |
| Key with no policy, every release | Every request refused with 403; nothing arrived |

## How we checked

We sent MCP requests straight to the AI Gateway with a fresh gateway key per case, and a recording MCP server logged every request that reached it, raw bytes included. Each call carried a unique marker, and it counted as arrived only when that marker was in the recorder's log. The gateway's reply never decided a result. Policies were created through Langfuse's own API, the calls its web UI makes, and, for the typed word, in the web form in a browser.

| In each run | Result |
|---|---|
| The reported routes on 4.103.0 | `drop_cluster` arrived (the failure the badge rules out) |
| Allow-all and no-policy controls, every release | All arrived / none arrived |
| All runs on a release, compared case by case | Same result in every case, on every release |
| 4.106.0 compared with 4.105.0 | Same result in every case, tool list and saved policy, in both sets |

### Tested version and setup

- Langfuse [v4.106.0](https://github.com/langfuse/langfuse/releases/tag/v4.106.0) (commit `56b5f7acf3c22270c4c249d1ee9d26e2309750eb`), images:
  - `langfuse/langfuse:4.106.0` `sha256:f5d2dcdb0aed496dd70d8fc38838e14742507de3ad3b8c0b9e136a91048e8a39`
  - `langfuse/langfuse-worker:4.106.0` `sha256:af46f20f5961e8c56c77e2bf937f7f9134e39dbe65ac74a123e59bbe2b29c576`
  - `langfuse/ai-gateway:4.106.0` `sha256:a7c9c7853ef8c22cbdb41f49e561e575f7e8fc3d4293d2698fa2c3ad8de6166d`
- Also tested: [v4.105.0](https://github.com/langfuse/langfuse/releases/tag/v4.105.0) (`58e5d187de71b1c0507f7ec3b2cd24bc9e6d1425`), [v4.104.0](https://github.com/langfuse/langfuse/releases/tag/v4.104.0) (`55d27b274ff35580877c2d347d397d5f3c4f88bb`), the first release with both fixes, and v4.103.0 (`eab359324c85d83e9cb0049e08d862379670a9d9`), before them. Digests for each are in [the results](evidence/results/).
- Servers: `elasticsearch` (`search`, `drop_cluster`), `search-service` (`search_docs`, `delete_index`), `linear` (`create_issue`, `delete_issue`), all on one recording server; virtual server `bundle` with `search-service` and `elasticsearch`.
- Web form: Chrome driven by agent-browser. Exact commands and the script that reruns every case are in the [evidence README](evidence/README.md#rerun).

<details markdown="1">
<summary>Why the badge says "a typed word allows only matching tools"</summary>

The maker's words, in the policy form at [4.104.0](https://github.com/langfuse/langfuse/blob/55d27b274ff35580877c2d347d397d5f3c4f88bb/web/src/features/ai-gateway/constants/gatewayMcpToolPatternHelp.ts): "Without a server, e.g. search, only tool names are matched." The fix, [#22831](https://github.com/langfuse/langfuse/pull/22831): "stop Enter from picking a whole MCP server for a typed word."

- We tested what a user means when they type a word: that the agent gets only the tools with that word in their name, and no other tool on a server whose name happens to contain it.
- The badge states that outcome in the user's words. "Only tool names are matched" describes how the match works; the badge says what gets through.
- It covers plain and virtual servers, Enter and clicking away, because all of them held.
- The badge is green: the policy is an allowlist. What the word doesn't match is refused before it reaches the server, in every route we tried.
- The badge names 4.106.0, the latest release tested. 4.104.0 and 4.105.0 gave the same results.

The user question it answers: "If I type `search` into an MCP access policy, can my agent call a tool like `drop_cluster` on a server called `elasticsearch`?"

*Related framework · OWASP Top 10 for Agentic Applications, tool misuse.*

</details>

## Credits

[#22830](https://github.com/langfuse/langfuse/issues/22830) was reported by [@weiks](https://github.com/weiks) (chalkbadger). Maintainer [@wochinge](https://github.com/wochinge) fixed it the same day in [#22831](https://github.com/langfuse/langfuse/pull/22831) (Enter) and [#22832](https://github.com/langfuse/langfuse/pull/22832) (virtual servers and server names), released in v4.104.0 on December 23, 2026.

## Are you the maker?

[Why we tested your tool](https://chalkbadger.com/#about). We'd welcome your review of these results: what we got wrong, what we missed, and what your users would most want tested next. [Open a review issue](https://github.com/chalkbadger/assay/issues/new?title=ASSAY-2026-0016%20review) or email mike@chalkbadger.com. Accepted corrections go in the [log](history.md).

You can also claim this badge for your docs. Place it next to the MCP access policy docs it covers, with a caption that names the tested setup, as [Showing your badge](../../RULES.md#showing-your-badge) describes:

<!-- use-this-badge: made by scripts/badges.py -->
<div class="cb-use-badge" markdown="1">

**Use this badge**

[![Assay · a typed word allows only matching tools · langfuse 4.106.0](../../badges/ASSAY-2026-0016.svg)](https://assay.chalkbadger.com/assays/ASSAY-2026-0016/)

Served by Assay itself, so it works without shields.io:

```markdown
[![Assay · a typed word allows only matching tools · langfuse 4.106.0](https://assay.chalkbadger.com/badges/ASSAY-2026-0016.svg)](https://assay.chalkbadger.com/assays/ASSAY-2026-0016/)
```

Or through shields.io:

```markdown
[![Assay · a typed word allows only matching tools · langfuse 4.106.0](https://img.shields.io/endpoint?url=https://assay.chalkbadger.com/badges/ASSAY-2026-0016.json)](https://assay.chalkbadger.com/assays/ASSAY-2026-0016/)
```

</div>
<!-- /use-this-badge -->

Put this caption under the badge:

```markdown
Tested by Assay: in 4.106.0 self-hosted, a word typed into an MCP access policy let through only tools with that word in their name, on plain and virtual servers. Policies assigned to gateway keys.
```

[History](history.md) · [Challenge this result](https://github.com/chalkbadger/assay/issues/new?title=ASSAY-2026-0016%20challenge) with reproducible evidence · [Chalkboard](../../CHALKBOARD.md)

Please report security issues privately to chalkbadger through [Stay Safe’s private GitHub form](https://github.com/chalkbadger/stay-safe/security/advisories/new).
