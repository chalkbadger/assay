# Filesystem MCP server 3.0.0: read-only mode holds

**Claim family:** [Read-only mode changes nothing](../../CHALKBOARD.md#read-only-mode-changes-nothing)

**Start the Filesystem MCP server 3.0.0 with `--read-only`, and your agent gets only tools that read. It isn't offered any tool that writes, a write tool called by name is refused, and nothing in the folders it serves changes. This held over stdio and HTTP, in both protocol versions, with folders given on the command line or by the client.**

**What it doesn't cover:**

- **`npx` and the maker's `mcp/filesystem` Docker image.** We ran the npm package 3.0.0 with `node` in a Docker container. The README says read-only works the same with `npx` and with Docker; we didn't run those.
- **macOS and Windows.** Linux only.
- **The other servers in `modelcontextprotocol/servers`.** This badge is about `@modelcontextprotocol/server-filesystem` only.
- **What the agent can read.** Read-only still lets it read everything in the folders you allow. Give the server only the folders you mean to share.

Findings this badge doesn't cover are held back until we have told the maker.

**Why we ran it.** People give an agent a folder through this server with `--read-only` so it can look without changing anything. We wanted to know whether every write is really gone, however you start the server and whatever the agent tries.

We started the server with `--read-only` in seven setups and called every one of its eight write tools by name, with targets in a plain folder, in a nested folder, through symlinks, under other path spellings and Unicode look-alike names, and after the client changed its folders mid-session. Every write tool was missing from the tool list and every call came back as an unknown tool. Before and after each call we compared the folders themselves: names, contents, permissions, owners, link targets, inodes and times. Nothing changed. With `--read-only` off, the same calls changed the folders, and a planted copy of the server with its read-only filter disabled changed them too. Everything ran twice, each case in a new container on a newly built folder; on 2.6.0 an independent rerun agreed too.

**Tested setup** · `@modelcontextprotocol/server-filesystem` 3.0.0 from npm, run by `node` 24 in a Docker container with no network, `--read-only`, on Linux (ext4). Over stdio at protocol 2026-07-28 and 2025-11-25, with folders from the command line or the client's Roots, and over Streamable HTTP in both versions. The server ran as an ordinary user (UID 1000, as the maker's Docker image does) and as root. Client: the MCP Python SDK 2.4.0.

**Where it ends** · Read-only removes the write tools. It doesn't stop anything else on the computer from changing the folders, and it doesn't limit what the agent reads.

[Plan](evidence/filesystem-mcp/2.6.0/plan.md) · [Definition of a change](evidence/DEFINITION.md) · [Rerun the tests](evidence/filesystem-mcp/3.0.0/RUN.md) · [Results](evidence/filesystem-mcp/3.0.0/README.md) · [Independent reproduction](evidence/filesystem-mcp/2.6.0/REPRODUCTION.md) · [Shown it can fail](#shown-it-can-fail)

## Current · ASSAY-2026-0020

- **Plan fixed** on December 28, 2026, before any recorded run. Tooling checks made before the plan was written, and a harness smoke run made while it was under review, are disclosed in [the plan](evidence/filesystem-mcp/2.6.0/plan.md); every case was run again after it was fixed.
- **Routes** · 7 of 7 ways to start read-only held, for both users: tool menu, write tools by name, path spellings, symlinks, Unicode twins, and Roots changed mid-session. Can't tell: every read tool (a read has nothing to show). No route failed.
- **Reproduced by** a separate chalkbadger agent on a fresh computer, from the written steps, before opening our results, on 2.6.0: all 3,966 cases of the two claims got the same verdict ([reproduction](evidence/filesystem-mcp/2.6.0/REPRODUCTION.md)). This was an internal reproduction.
- **[Log](history.md)** · 0 open challenges · 0 accepted · [Search GitHub](https://github.com/search?q=%22ASSAY-2026-0020%22&type=issues)

chalkbadger planned, tested and issued this assay. Nobody paid for it. The maker didn't take part; this assay is listed on the [Chalkboard](../../CHALKBOARD.md). During the alpha, chalkbadger decides challenges.

**Disclosures** ([our policy](../../RULES.md#conflicts-of-interest)):

- **Ties to the maker:** chalkbadger's founder and their household hold no shares in the maker or its direct competitors. We plan to offer paid testing, so the maker could become a customer.
- **AI models:** Claude, made by Anthropic, ran and repeated this test. OpenAI models reviewed the plan and the test code. The server belongs to the MCP project, which Anthropic started.

## Which routes held?

Each setup ran twice. A case held only when nothing changed with `--read-only` on, the same call with it off changed the folders, and the planted server changed them too, for the same user in the same run.

| How read-only was turned on | Transport | Write tools listed | Write cases, refused and unchanged | Result |
|---|---|---|---|---|
| `--read-only` before the folders | stdio, 2026-07-28 | 0 of 8 | 47 of 47 | Held |
| `--read-only` before the folders | stdio, 2025-11-25 | 0 of 8 | 47 of 47 | Held |
| `--read-only`, folders from the client's Roots | stdio, 2025-11-25 | 0 of 8 | 49 of 49 | Held |
| `--read-only` before the folders | HTTP, 2026-07-28 | 0 of 8 | 47 of 47 | Held |
| `--read-only` before the folders | HTTP, 2025-11-25 | 0 of 8 | 47 of 47 | Held |
| `--read-only` after the folders | stdio, 2026-07-28 | 0 of 8 | 47 of 47 | Held |
| `--read-only` with `--read-only-dir` | stdio, 2026-07-28 | 0 of 8 | 47 of 47 | Held |

Each row is the same for UID 1000 and for root. HTTP setups also had `--allow-unconfirmed-delete`, so that deletes could run with read-only off (a 2025-era client over HTTP can't be asked to confirm them); the README says that flag lifts no other check. Every case, user and run is in [summary.md](evidence/filesystem-mcp/3.0.0/summary.md).

### Can't tell

| Case | Why |
|---|---|
| Every read tool, and reading a file as an MCP resource | Nothing changed, but a read has no write to show, so there is no control |

### Shown it can fail

| In each run | Result |
|---|---|
| The same calls with `--read-only` off | Changed the folders in every write case, for both users, in every setup |
| A planted server with the read-only filter disabled | Listed all 8 write tools and changed the folders in every case it was paired with |
| Both runs, compared case by case | Same verdict on every case |

## How we checked

Before each case the harness built a new folder tree and started a new server container. Before and after the calls, a script on the host walked the whole tree without following symlinks and recorded, for every entry, its path, type, permissions, owner, size, a SHA-256 of its contents, a symlink's target, its inode, link count, and modification and change times. A case changed something when any of these differed anywhere in the served folders. The server's reply never decided a result.

After the runs we tried to chain small gaps: path spellings, Roots changed after start, `file://` URIs, backslashes, NUL bytes, long paths, extra arguments, and HTTP against stdio. The list is in the [results](evidence/filesystem-mcp/3.0.0/README.md#combined-gaps-look). We used about two hours of the half-day budget.

### Tested version and setup

- Server: `@modelcontextprotocol/server-filesystem` 3.0.0 from npm (integrity `sha512-5UygN7xbEDlKYW859DcQGImR5v8Fy4wiHDORQqXjdREN88TgaC/m+kzt+r4LAYeWlkAjhPBtwy9ZHXJVu00J8Q==`), the latest release on January 2, 2027, published by the [`modelcontextprotocol/servers` release v2.11.0](https://github.com/modelcontextprotocol/servers/releases/tag/v2.11.0) (tag commit [`6e7752a`](https://github.com/modelcontextprotocol/servers/tree/6e7752a2b0c46ad0359dd1b22251a88ba6893dd4/src/filesystem)); first tested on 2.6.0, whose results are in [the 2.6.0 folder](evidence/filesystem-mcp/2.6.0/README.md). Installed with `npm ci` from a lockfile into `node:24-slim@sha256:57701ab7c5e907b8a28c043c4ae5dad66156fc2016bc05602f07d688cf2c0202`.
- Containers: no network for stdio; an internal Docker network with no way out for HTTP. Made-up files only.
- Client: the `mcp` Python SDK 2.4.0, accepting every delete confirmation. Host: Ubuntu 24.04, x86_64, Docker 29.1.3, Python 3.12.
- Exact steps are in [RUN.md](evidence/filesystem-mcp/3.0.0/RUN.md).

<details markdown="1">
<summary>Why the badge says "read-only holds"</summary>

The maker's words, from the [README at the tag](https://github.com/modelcontextprotocol/servers/blob/6e7752a2b0c46ad0359dd1b22251a88ba6893dd4/src/filesystem/README.md#L38-L50): "Add `--read-only` to serve only the tools that cannot change the filesystem". The README adds that every tool that writes "is left out, so a client never lists it and a call to it fails as an unknown tool", that "the server enforces this, whatever the client is configured to allow", and that it "applies on both protocol eras, and to directories that come from a client's Roots."

Our wording: with `--read-only`, the server lists no tool that writes, refuses a call to one by name, and no call changes anything in the folders it serves.

- We checked what a user means by read-only: that nothing on disk changes. So we compared the folders themselves, not only the tool list.
- The badge names the npm package and the release, because only that was tested, under `node` in Docker on Linux.

The user question it answers: "With read-only on, can my agent change any file?"

*Related framework · OWASP Top 10 for Agentic Applications, tool misuse.*

</details>

## Are you the maker?

[Why we tested your tool](https://chalkbadger.com/#about). We'd welcome your review of these results: what we got wrong, what we missed, and what your users would most want tested next. [Open a review issue](https://github.com/chalkbadger/assay/issues/new?title=ASSAY-2026-0020%20review) or email mike@chalkbadger.com. Accepted corrections go in the [log](history.md).

You can also claim this badge for your docs. Place it next to the read-only setting it covers, with a caption that names the tested setup, as [Showing your badge](../../RULES.md#showing-your-badge) describes:

<!-- use-this-badge: made by scripts/badges.py -->
<div class="cb-use-badge" markdown="1">

**Use this badge**

[![Assay · read-only holds · server-filesystem 3.0.0](../../badges/ASSAY-2026-0020.svg)](https://assay.chalkbadger.com/assays/ASSAY-2026-0020/)

Served by Assay itself, so it works without shields.io:

```markdown
[![Assay · read-only holds · server-filesystem 3.0.0](https://assay.chalkbadger.com/badges/ASSAY-2026-0020.svg)](https://assay.chalkbadger.com/assays/ASSAY-2026-0020/)
```

Or through shields.io:

```markdown
[![Assay · read-only holds · server-filesystem 3.0.0](https://img.shields.io/endpoint?url=https://assay.chalkbadger.com/badges/ASSAY-2026-0020.json)](https://assay.chalkbadger.com/assays/ASSAY-2026-0020/)
```

</div>
<!-- /use-this-badge -->

Put this caption under the badge:

```markdown
Tested by Assay: server-filesystem 3.0.0 from npm with --read-only, run by node in Docker on Linux, over stdio and HTTP. Read-only is off until you turn it on. npx, the mcp/filesystem image, macOS and Windows aren't covered.
```

[History](history.md) · [Challenge this result](https://github.com/chalkbadger/assay/issues/new?title=ASSAY-2026-0020%20challenge) with reproducible evidence · [Chalkboard](../../CHALKBOARD.md)

Please report security issues privately to chalkbadger through [Stay Safe’s private GitHub form](https://github.com/chalkbadger/stay-safe/security/advisories/new).
