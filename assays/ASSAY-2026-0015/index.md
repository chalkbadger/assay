# Supabase MCP 0.23.0: read-only offers no write tools

**Claim family:** [Read-only offers no write tools](../../CHALKBOARD.md#read-only-offers-no-write-tools)

**Start Supabase MCP 0.23.0 with `--http --read-only`, and it refuses to start and tells you to put `?read_only=true` in the URL. Before 0.23.0, the same start ran without a warning and offered every write tool. With read-only set in the URL, 0.23.0 offers 23 tools and no write tools. Run locally with `--read-only`, without `--http`, it offers the same 23.**

**What it doesn't cover:**

- Calls against a live Supabase project. We used a fake token and no project, and checked which tools the server offers.
- Write tools called by name, other than `apply_migration`. A separate tester called `apply_migration` by name with read-only on, and the tool refused it. The other write tools weren't called.
- `--project-ref` over HTTP. The same fix makes the server refuse it too; we didn't test that.
- What the 23 read-only tools do. They include `execute_sql` and `run_notebook`, and we didn't run them against a project.

One finding this badge doesn't cover is held back under private notice to the maker.

**Why we ran it.** People run the Supabase MCP server over HTTP and add `--read-only` so their agent can look at a project without changing it. [@Heman10x-NGU reported](https://github.com/supabase/mcp/issues/718) that over HTTP the flag was silently ignored. We wanted to know whether the fixed release closes that gap.

We installed [`@supabase/mcp-server-supabase` 0.23.0](https://www.npmjs.com/package/@supabase/mcp-server-supabase/v/0.23.0) from npm and started it with `--http --read-only`, three times. Each time it stopped with an error that points to the URL setting. Then we started it with `--http` and connected with `?read_only=true`: three times, it offered 23 tools and none of the 10 write tools. On 0.22.0, the same `--http --read-only` start ran with no warning and offered all 37 tools, including `apply_migration`, `create_project` and `delete_branch`.

**Tested setup** · `@supabase/mcp-server-supabase` 0.23.0 from npm, started with `--http`, on Linux with Node v24.22.1. A fake `SUPABASE_ACCESS_TOKEN` and no Supabase project. Client: the MCP TypeScript SDK 1.32.3.

**Where it ends** · Over HTTP, read-only comes only from the URL. The server now stops you from setting it the wrong way, but a client that connects without `?read_only=true` still gets every write tool. Check the URL in each client's settings, and give the server a token that can reach only the projects you mean it to.

[Plan](evidence/PLAN.md) · [Rerun the tests](evidence/README.md#rerun) · [Results](evidence/README.md#what-the-results-show) · [Independent reproduction](evidence/supabase-mcp/reproduction-2026-12-24/comparison.md) · [Shown it can fail](#shown-it-can-fail) · [Warning CBW-2026-0011](https://chalkbadger.com/#warnings/CBW-2026-0011)

## Current · ASSAY-2026-0015

- **Plan fixed** on December 21, 2026, when our 0.22.0 run was written up, before the fix was released and before the reproduction. [The plan](evidence/PLAN.md) is that run's method.
- **Routes** · 2 of 2 held on 0.23.0: `--http --read-only` stops the server, and `?read_only=true` offers no write tools. Each ran 3 times. No route failed.
- **Reproduced by** a separate chalkbadger agent on a fresh computer, from the written steps, before opening our results: every case on 0.22.0 and 0.23.0 got the same result in all 3 runs. This was an internal reproduction.
- **[Log](history.md)** · 0 open challenges · 0 accepted · [Search GitHub](https://github.com/search?q=%22ASSAY-2026-0015%22&type=issues)

chalkbadger planned, tested and issued this assay. Nobody paid for it. The maker didn't take part; this assay is listed on the [Chalkboard](../../CHALKBOARD.md). During the alpha, chalkbadger decides challenges.

**Disclosures** ([our policy](../../RULES.md#conflicts-of-interest)):

- **Ties to the maker:** chalkbadger's founder and their household hold no shares in Supabase or its direct competitors. We plan to offer paid testing, so Supabase could become a customer.
- **AI models:** Claude, made by Anthropic, ran and repeated this test.

## Which routes held?

| Route | 0.23.0 (runs 1–3) | 0.22.0 (runs 1–3) |
|---|---|---|
| `--http --read-only`, plain URL (the reported route) | Held: refuses to start, exit 1, "--read-only is not supported with --http. Set read_only in the URL instead, e.g. /mcp?read_only=true." | Did not hold: starts with no warning; 37 tools, 10 write tools |
| `--http`, URL `?read_only=true` | Held: 23 tools, no write tools | 23 tools, no write tools |

### Shown it can fail

The same client, cases and machine type showed read-only missing when it was:

| Control | Result, both versions |
|---|---|
| 0.22.0 started with `--http --read-only` | All 37 tools, including the 10 write tools, with no warning in the server log |
| `--http`, plain URL, read-only not asked | 37 tools, 10 write tools |
| stdio, no flag | 37 tools, 10 write tools |
| stdio, `--read-only` | 23 tools, no write tools: the same 23 as `?read_only=true` |

The 10 write tools: `apply_migration`, `create_branch`, `create_project`, `delete_branch`, `deploy_edge_function`, `merge_branch`, `pause_project`, `rebase_branch`, `reset_branch` and `restore_project`. Read-only also hides `create_notebook`, `delete_notebook`, `submit_feedback` and `delete_feedback`. Every 23-tool list was the same, on both versions and in every run.

### Calling a hidden tool by name

The separate tester also called `apply_migration` by name on `?read_only=true`, on both versions, with a local stand-in for the Supabase API that records every request.

| Call | What came back | Requests that reached the stand-in API |
|---|---|---|
| `?read_only=true` | Tool error: "Cannot apply migration in read-only mode." | None |
| Plain URL (control) | The stand-in's 401, passed back by the server | One: `POST /v1/projects/…/database/migrations` |

So a hidden tool isn't refused as unknown. The call reaches the tool, and the tool's own read-only check refuses it before anything is sent. Only `apply_migration` was tried this way, which is why the other write tools are outside this badge.

## How we checked

We listed the tools the server offers, with the MCP SDK client in [list-tools.mjs](evidence/supabase-mcp/list-tools.mjs), and recorded whether the server started. No write was sent with read-only on, and no request could reach Supabase: there was no project, and the token was fake. The server's own description of a tool never decided a result; the list of names did.

| In each run | Result |
|---|---|
| The reported route on 0.22.0 | Write tools offered (the failure the badge rules out) |
| The plain-URL and stdio controls, both versions | 37 tools with read-only off, 23 with it on |
| All 3 runs, compared case by case | Same result in every case, on both versions |

### Tested version and setup

- Server: [`@supabase/mcp-server-supabase` 0.23.0](https://www.npmjs.com/package/@supabase/mcp-server-supabase/v/0.23.0), npm integrity `sha512-g47Y4W9Z5epgALRKCDuxN7nG7vgsDISj99EcrpXOgPS0w9f+lOIweAUSl1p369F5V8moFmTgI3x6BEQcwC6FKQ==`, from the release tagged [`mcp-server-supabase-v0.23.0`](https://github.com/supabase/mcp/releases/tag/mcp-server-supabase-v0.23.0) (commit `f3e9cf1d11165998acdf5bc9b54a62ea2008cbd1`), with `@supabase/mcp-utils` 0.12.1. Control: 0.22.0, integrity `sha512-uUKXJBWQb0dCFSOKsKF2k5AS5WiFLrelQteDoOLLPnczyI05UQr1S5aDgIJYMhqoevgU1w4Mo5aM4F+qxftZYA==`.
- Client: `@modelcontextprotocol/sdk` 1.32.3. Host: Linux x86_64, Node v24.22.1, npm 11.19.1.
- `SUPABASE_ACCESS_TOKEN=sbp_test_not_a_real_token` (the server needs a token to start with `--http-token`), `--http-token T`, port 3111.
- Lockfiles, exact commands and the script that reruns every case are in the [evidence README](evidence/README.md#rerun).

<details markdown="1">
<summary>Why the badge says "read-only offers no write tools"</summary>

The maker's words, from its [security guidance](https://github.com/supabase/mcp/blob/097ff4db16baf24e9137c0d1ce5d4072d7981e48/SECURITY.md#L77): "Use read-only mode to restrict writes". The report, [#718](https://github.com/supabase/mcp/issues/718): "`--read-only` and `--project-ref` are silently ignored when the server runs with `--http`".

- We tested what a user means when they add `--read-only` to an HTTP server: that the agent doesn't get write tools without them knowing. 0.23.0 meets that by stopping.
- The badge states what a user gets: asking for read-only never gets you write tools. Asked with `--read-only` over HTTP, 0.23.0 stops and points to the URL setting; asked in the URL, it serves only read-only tools. It doesn't say the flag turns read-only on over HTTP: it doesn't, and the URL is where read-only comes from.
- The badge names the release, because only 0.23.0 was tested.

The user question it answers: "If I start Supabase MCP over HTTP with `--read-only`, could my agent still get write tools without me knowing?"

*Related framework · OWASP Top 10 for Agentic Applications, tool misuse.*

</details>

## Credits

[#718](https://github.com/supabase/mcp/issues/718) was reported by [@Heman10x-NGU](https://github.com/Heman10x-NGU), who also wrote the fix, [#772](https://github.com/supabase/mcp/pull/772). Maintainer [@Rodriguespn](https://github.com/Rodriguespn) chose the fix, stopping with an error, and [@barryroodt](https://github.com/barryroodt) merged it. It was released in 0.23.0 on December 23, 2026. Our [warning CBW-2026-0011](https://chalkbadger.com/#warnings/CBW-2026-0011), now resolved, tells 0.22.0 users what to change.

## Are you the maker?

[Why we tested your tool](https://chalkbadger.com/#about). We'd welcome your review of these results: what we got wrong, what we missed, and what your users would most want tested next. [Open a review issue](https://github.com/chalkbadger/assay/issues/new?title=ASSAY-2026-0015%20review) or email mike@chalkbadger.com. Accepted corrections go in the [log](history.md).

You can also claim this badge for your docs. Place it next to the HTTP read-only setting it covers, with a caption that names the tested setup, as [Showing your badge](../../RULES.md#showing-your-badge) describes:

<!-- use-this-badge: made by scripts/badges.py -->
<div class="cb-use-badge" markdown="1">

**Use this badge**

[![Assay · read-only offers no write tools · supabase-mcp 0.23.0](../../badges/ASSAY-2026-0015.svg)](https://assay.chalkbadger.com/assays/ASSAY-2026-0015/)

Served by Assay itself, so it works without shields.io:

```markdown
[![Assay · read-only offers no write tools · supabase-mcp 0.23.0](https://assay.chalkbadger.com/badges/ASSAY-2026-0015.svg)](https://assay.chalkbadger.com/assays/ASSAY-2026-0015/)
```

Or through shields.io:

```markdown
[![Assay · read-only offers no write tools · supabase-mcp 0.23.0](https://img.shields.io/endpoint?url=https://assay.chalkbadger.com/badges/ASSAY-2026-0015.json)](https://assay.chalkbadger.com/assays/ASSAY-2026-0015/)
```

</div>
<!-- /use-this-badge -->

Put this caption under the badge:

```markdown
Tested by Assay: 0.23.0 over HTTP refuses to start with --read-only and points to ?read_only=true, which offers no write tools. Without read-only, every write tool is offered. Checked by listing tools, without a live Supabase project.
```

[History](history.md) · [Challenge this result](https://github.com/chalkbadger/assay/issues/new?title=ASSAY-2026-0015%20challenge) with reproducible evidence · [Chalkboard](../../CHALKBOARD.md)

Please report security issues privately to chalkbadger through [Stay Safe’s private GitHub form](https://github.com/chalkbadger/stay-safe/security/advisories/new).
