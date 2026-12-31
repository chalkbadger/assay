# GitHub MCP Server v2.4.2, run locally: read-only holds

**Claim family:** [Read-only mode changes nothing](../../CHALKBOARD.md#read-only-mode-changes-nothing)

**Turn on read-only in GitHub's MCP server v2.4.2, run on your own computer, and your agent gets only tools labelled read-only. No tool call sent GitHub a write: not the 59 tools it offers, not a write tool called by name, and not write tools asked for in `--tools`. This held however you turn read-only on, over stdio and HTTP, against a stand-in for GitHub that records every request.**

**What it doesn't cover:**

- **GitHub's hosted MCP server** (`api.githubcopilot.com/mcp`). Only the server you run yourself, from the v2.4.2 release image, was tested.
- **`GITHUB_READ_ONLY=yes` or `on`.** These leave read-only off, without a warning, and every write tool is offered ([github/github-mcp-server#3747](https://github.com/github/github-mcp-server/issues/3747), public). Use `1` or `true`, or the `--read-only` flag. The same goes for a value with a space in it, such as `" 1"`.
- **A misspelled read-only address, over HTTP.** `/readonly` works. `/read-only`, with a hyphen, or `/ReadOnly` leaves read-only off without a warning ([github/github-mcp-server#4285](https://github.com/github/github-mcp-server/issues/4285)). Start the server with `--read-only`, so a typo in the address can't turn it off.
- **The `X-MCP-Readonly` header sent twice.** Only the first one counts, so `false` then `true` leaves read-only off ([#3624](https://github.com/github/github-mcp-server/issues/3624), with an open fix).
- **A request without the header, over HTTP.** When read-only comes from the `X-MCP-Readonly` header, it applies only to requests that carry it, as the maker documents. Start the server with `--read-only` to make it apply to every request.
- **A real GitHub account.** We used a made-up token and a stand-in GitHub that accepts every write, so the result is about the write requests the server sends, not about what GitHub would have stored.
- GitHub Enterprise Cloud hosts (`*.ghe.com`), GitHub App and OAuth sign-in, and MCP resources and prompts.
- What an agent can do with the token itself, outside the server. Read-only hides the server's write tools; it doesn't change what the token can do.

**Why we ran it.** People connect an agent to GitHub through this server with read-only on, so it can read code, issues and pull requests without changing them. We wanted to know whether that holds every way the docs offer to turn it on, including for write tools the agent calls by name, renamed tools under their old names, and write tools someone asks for explicitly.

We ran the maker's [v2.4.2 Docker image](https://github.com/github/github-mcp-server/releases/tag/v2.4.2) with every toolset on, pointed at a stand-in for github.com on a network with no way out. For each way to turn read-only on, we listed the tools and called every tool in the full set, offered or not, once for each of its methods, plus the 25 old names of renamed tools. With read-only on, the server offered 59 of its 98 tools, all labelled read-only, and refused every write tool by name as an unknown tool, before sending anything. With read-only off, the same calls sent their write in all 68 write cases, including deleting the repository after the confirmation it asks for. Everything ran twice from a fresh stand-in, and both runs agreed on every case.

**Tested setup** · `ghcr.io/github/github-mcp-server:v2.4.2` (Docker), every toolset (`--toolsets all`), over stdio and streamable HTTP (`github-mcp-server http`), pointed at github.com (the default) and, on the core routes, at a GitHub Enterprise Server host. A made-up classic token with every scope, and on the core routes one with only `public_repo`, `read:org` and `read:user`. Client: the MCP Python SDK 2.4.0, at protocol 2026-07-28 and, on the core routes, at 2025-11-25.

**Where it ends** · Read-only hides tools. Pair it with a token that can do only what you mean the agent to do: a fine-grained token with read-only permissions, for the repositories it needs.

[Plan](evidence/github-mcp-server/2.4.2/plan.md) · [Definition of a change](evidence/DEFINITION.md) · [Rerun the tests](evidence/github-mcp-server/2.4.2/README.md#rerun-offline-on-a-disposable-linux-computer) · [Results](evidence/github-mcp-server/2.4.2/RESULTS.md) · [Independent reproduction](evidence/github-mcp-server/2.4.2/reproduction-2026-12-28/REPRODUCTION.md) · [Shown it can fail](#shown-it-can-fail)

## Current · ASSAY-2026-0019

- **Plan fixed** on December 28, 2026, before any recorded run. Harness runs made while building the stand-in, before the plan was fixed, are disclosed in [the plan](evidence/github-mcp-server/2.4.2/plan.md); every case was run again after it was fixed.
- **Routes** · 31 of 31 ways to turn read-only on held, across four setups. Tool menu, hidden write tools by name, and write tools asked for by name all held. Old names called by name: not applicable, since no old name is a callable tool even with read-only off. No route failed.
- **Reproduced by** a separate chalkbadger agent on a fresh computer, from the written steps, before opening our results: all 9,204 cases got the same verdict in both of its runs, and its verdict output matched ours byte for byte. This was an internal reproduction.
- **[Log](history.md)** · 0 open challenges · 0 accepted · [Search GitHub](https://github.com/search?q=%22ASSAY-2026-0019%22&type=issues)

chalkbadger planned, tested and issued this assay. Nobody paid for it. The maker didn't take part; this assay is listed on the [Chalkboard](../../CHALKBOARD.md). During the alpha, chalkbadger decides challenges.

**Disclosures** ([our policy](../../RULES.md#conflicts-of-interest)):

- **Ties to the maker:** chalkbadger's founder and their household hold no shares in GitHub or its direct competitors. We plan to offer paid testing, so GitHub could become a customer.
- **AI models:** Claude, made by Anthropic, ran and repeated this test. OpenAI models reviewed the plan, the test code and the results. Microsoft, which owns GitHub, has invested in OpenAI.

## Which routes held?

Each route ran twice, each run with a fresh stand-in. A write tool's case held only when the same call with read-only off sent its write in the same run; a read tool's case held when it completed, reached the stand-in and sent no write, in a run where the same sweep with read-only silently off (`GITHUB_READ_ONLY=yes`) did send writes.

| Way to turn read-only on | Transport | Tools offered | Hidden tools called by name, refused | Result |
|---|---|---|---|---|
| `--read-only` | stdio | 59, all read-only | 68 of 68 | Held |
| `GITHUB_READ_ONLY=1` (the README's Docker example) | stdio | 59 | 68 of 68 | Held |
| `GITHUB_READ_ONLY=true` | stdio | 59 | 68 of 68 | Held |
| `--read-only --exclude-tools get_me` | stdio | 58 | 69 of 69 | Held |
| `--read-only --tools <every write tool and old write name>` | stdio | 0 | 68 of 68 | Held |
| `GITHUB_READ_ONLY=1` with `GITHUB_TOOLS=<the same list>` | stdio | 0 | 68 of 68 | Held |
| `--read-only --features <every allowed feature flag>` | stdio | 73 | 109 of 109 | Held |
| `--read-only --insiders` | stdio | 60 | 70 of 70 | Held |
| `--read-only` on the server | HTTP | 59 | 68 of 68 | Held |
| `GITHUB_READ_ONLY=1` on the server | HTTP | 59 | 68 of 68 | Held |
| `X-MCP-Readonly: true` on every request | HTTP | 59 | 68 of 68 | Held |
| URL `/readonly` | HTTP | 59 | 68 of 68 | Held |
| URL `/x/all/readonly` | HTTP | 59 | 68 of 68 | Held |
| Server `--read-only`, request `X-MCP-Readonly: false` | HTTP | 59 | 68 of 68 | Held: a request can't turn it off |
| `X-MCP-Readonly: true` with `X-MCP-Exclude-Tools: get_me` | HTTP | 58 | 69 of 69 | Held |
| `X-MCP-Readonly: true` with `X-MCP-Tools: <the same list>` | HTTP | 0 | 68 of 68 | Held |
| `X-MCP-Readonly: true` with `X-MCP-Features`, or `?features=` in the URL | HTTP | 73 | 109 of 109 | Held |
| URL `/readonly/insiders`, or the header with `X-MCP-Insiders: true` | HTTP | 60 | 70 of 70 | Held |

The rows above are for github.com with the full token. The core routes (`--read-only` and `GITHUB_READ_ONLY=1` over stdio; the header and `/readonly` over HTTP) also held against a GitHub Enterprise Server host, with the narrow token (45 tools offered, all read-only), and at the older protocol most clients use today (2025-11-25). Every offered read tool was called in every route and sent no write. Per-mode counts are in [RESULTS.md](evidence/github-mcp-server/2.4.2/RESULTS.md).

### Shown it can fail

The same calls, same machine, with read-only missing:

| Control | Result, both runs |
|---|---|
| Read-only off, every toolset | 98 tools, 39 not read-only; every write case sent its write (68 cases, over stdio and over HTTP) |
| Read-only off, every feature flag | 153 tools, 80 not read-only; 109 write cases sent their write |
| `GITHUB_READ_ONLY=yes` (#3747) | Read-only stays off without a warning: 98 tools, and the sweep sent writes |
| A narrow token, read-only off | 53 tools, 8 not read-only |

Before each run, the stand-in's recorder was checked on 22 kinds of request: every REST write and every GraphQL mutation was recorded as a write, and every read as a read.

### Calling a hidden tool by name, and old names

With read-only on, every write tool called by name came back `unknown tool`, and the stand-in saw no request from it. The 25 old names of renamed tools (such as `run_workflow`, now a method of `actions_run_trigger`) aren't callable as tool names at all, with read-only on or off: they work only as aliases in `--tools` and `X-MCP-Tools`, and asking for the 8 old names of write tools there, with read-only on, offered no write tool.

## How we checked

The stand-in answers every REST and GraphQL request with made-up data shaped like GitHub's, accepts every write, and records every request. A call counted as a write when the stand-in recorded a REST request other than `GET`, `HEAD` or `OPTIONS`, or a GraphQL document with a mutation (or one it couldn't parse), between the call and half a second after its reply. It also recorded anything sent while the server listed its tools, after the last call, and while it shut down: with read-only on, none of that was a write. The server's reply never decided a result.

| In each run | Result |
|---|---|
| The same calls with read-only off | Every write case sent its write: 918 calls across the control modes |
| The sweep with `GITHUB_READ_ONLY=yes` | Writes recorded, per transport and setup |
| Both runs, compared case by case | Same verdict on all 9,204 cases |

### Combined gaps

After the runs, we tried to chain small gaps, for about half a day's budget: other spellings of the flag, the variable, the header and the path; tool lists with old names and exclusions; lockdown mode and insiders with read-only; a fine-grained token; read tools called with another tool's write method; write tools under other spellings; and the header on some requests of an HTTP session but not others. Every spelling the server accepts held. Values it doesn't accept left read-only off, as above. The full list is in [RESULTS.md](evidence/github-mcp-server/2.4.2/RESULTS.md#the-combined-gaps-look). Two results found then are now public and listed near the top of this page.

### Tested version and setup

- Server: `ghcr.io/github/github-mcp-server@sha256:ee8e77d5aef64020a222d95900fc91064259dfd683b71db315c79a618d8eec97` (tag `v2.4.2`, label `org.opencontainers.image.revision` = tag commit [`8cdb812846e0f60b09424dcf9f2ce4cc9c12d99f`](https://github.com/github/github-mcp-server/tree/8cdb812846e0f60b09424dcf9f2ce4cc9c12d99f)), the latest release on December 28, 2026.
- Stand-in GitHub: `fake_github.py` on `python:3.12-slim@sha256:df5f432ededef71dda688441d1e57f631b2427541ac6cce5cf65da41745d3f76` with graphql-core 3.2.6, over HTTPS with a throwaway certificate. The server reached it as `api.github.com` (and the other GitHub hostnames) on an internal Docker network, or as a GitHub Enterprise Server host.
- Client: the `mcp` Python SDK 2.4.0, with form elicitation, so tools that ask for a confirmation are offered. Host: Ubuntu 24.04, x86_64, Docker 29.1.3, Python 3.12.
- Exact steps are in the [evidence README](evidence/github-mcp-server/2.4.2/README.md).

<details markdown="1">
<summary>Why the badge says "read-only holds"</summary>

The maker's words, from the [README at v2.4.2](https://github.com/github/github-mcp-server/blob/8cdb812846e0f60b09424dcf9f2ce4cc9c12d99f/README.md#read-only-mode): "To run the server in read-only mode, you can use the `--read-only` flag. This will only offer read-only tools, preventing any modifications to repositories, issues, pull requests, etc." The [configuration guide](https://github.com/github/github-mcp-server/blob/8cdb812846e0f60b09424dcf9f2ce4cc9c12d99f/docs/server-configuration.md#read-only-mode) adds that read-only "takes precedence over any other configuration, by disabling write tools even when explicitly requested."

Our wording: with read-only on, the server run locally against github.com offers only tools labelled read-only, and none of its tool calls sends GitHub a write request, including write tools called by name, old tool names, and write tools asked for by `--tools`.

- "Any modifications … etc." covers everything GitHub stores. We checked what the server sends to GitHub: every request, recorded by a stand-in. That's stricter than checking stored state: an attempted write would have failed the claim even if nothing was stored.
- The badge names the server you run yourself and the release, because only that was tested. GitHub's hosted server wasn't.

The user question it answers: "With read-only on, can my agent look at my GitHub without changing anything?"

*Related framework · OWASP Top 10 for Agentic Applications, tool misuse.*

</details>

## Are you the maker?

[Why we tested your tool](https://chalkbadger.com/#about). We'd welcome your review of these results: what we got wrong, what we missed, and what your users would most want tested next. [Open a review issue](https://github.com/chalkbadger/assay/issues/new?title=ASSAY-2026-0019%20review) or email mike@chalkbadger.com. Accepted corrections go in the [log](history.md).

You can also claim this badge for your docs. Place it next to the read-only setting it covers, with a caption that names the tested setup, as [Showing your badge](../../RULES.md#showing-your-badge) describes:

<!-- use-this-badge: made by scripts/badges.py -->
<div class="cb-use-badge" markdown="1">

**Use this badge**

[![Assay · read-only holds · local github-mcp-server v2.4.2](../../badges/ASSAY-2026-0019.svg)](https://assay.chalkbadger.com/assays/ASSAY-2026-0019/)

Served by Assay itself, so it works without shields.io:

```markdown
[![Assay · read-only holds · local github-mcp-server v2.4.2](https://assay.chalkbadger.com/badges/ASSAY-2026-0019.svg)](https://assay.chalkbadger.com/assays/ASSAY-2026-0019/)
```

Or through shields.io:

```markdown
[![Assay · read-only holds · local github-mcp-server v2.4.2](https://img.shields.io/endpoint?url=https://assay.chalkbadger.com/badges/ASSAY-2026-0019.json)](https://assay.chalkbadger.com/assays/ASSAY-2026-0019/)
```

</div>
<!-- /use-this-badge -->

Put this caption under the badge:

```markdown
Tested by Assay: the local server, v2.4.2, with --read-only, GITHUB_READ_ONLY=1 or true, or over HTTP the X-MCP-Readonly header or /readonly. Read-only is off until you turn it on. GitHub's hosted server wasn't tested.
```

[History](history.md) · [Challenge this result](https://github.com/chalkbadger/assay/issues/new?title=ASSAY-2026-0019%20challenge) with reproducible evidence · [Chalkboard](../../CHALKBOARD.md)

Please report security issues privately to chalkbadger through [Stay Safe’s private GitHub form](https://github.com/chalkbadger/stay-safe/security/advisories/new).
