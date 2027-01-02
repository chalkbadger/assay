# Filesystem MCP server 3.0.0: read-only folders hold

**Claim family:** [Read-only folders stay unchanged](../../CHALKBOARD.md#read-only-folders-stay-unchanged)

**Start the Filesystem MCP server 3.0.0 with `--read-only-dir <folder>`, and your agent can't write into that folder through the server, while it can still write in your other folders. Writes, edits, new folders, moves, copies in and deletes inside it were all refused, whether the agent named the folder directly, through a symlink, by another path spelling, by a look-alike Unicode name, by moving its parent, or while someone renamed folders under the server as it worked.**

**What it doesn't cover:**

- **Hard links.** If a file in a writable folder is a hard link to a file in the read-only folder, writing it changes the read-only file too. The maker documents this: checks follow the path you pass, and writing a hard-linked file "changes the content at every name". We saw it in every setup. Don't hard-link protected files into writable folders.
- **A wrong-case folder in the middle of a path on a case-insensitive disk** (`REF/notes.md` when the folder is `Ref`). The server refuses these whether or not the folder is read-only, so we can't tell whether the protection is what stops them. Other-case names it does accept, such as moving `REF` or writing `Ref/NOTES.MD`, were refused inside the read-only folder.
- **`npx`, the maker's `mcp/filesystem` Docker image, macOS and Windows.** We ran the npm package 3.0.0 with `node` in Docker on Linux. On Windows the maker says the rename race is narrowed, not closed.
- **Changes made outside the server.** The protection is in the server; any other program on the computer can still change the folder. The maker recommends making protected folders read-only in the operating system too.
- **The other servers in `modelcontextprotocol/servers`.**

Findings this badge doesn't cover are held back until we have told the maker.

**Why we ran it.** People give an agent a workspace it may change and a reference folder it must not, and mark the reference folder with `--read-only-dir`. We wanted to know whether any write tool can get into that folder, by any route the server offers, and whether the workspace stays writable.

We marked two folders read-only, one nested inside the writable workspace and one beside it, and sent every write tool at them in eight setups: directly, through symlinks to the folder, its parent or a file in it, under other path spellings, under Unicode look-alike names, by moving the folder or its parent, and in five races where a second process renamed folders and symlinks thousands of times while the server took 600 calls. We also tested Roots that replace the folders mid-session, `--confine-roots`, a read-only folder also listed as writable or named through a symlink, and a case-insensitive disk. Before and after each case we compared the folders themselves. Nothing inside a read-only folder changed. The same write tools still changed files in the workspace. With `--read-only-dir` off, the same calls changed the read-only folders, and so did a planted copy of the server that ignores the marking. Everything ran twice; on 2.6.0 an independent rerun agreed too.

**Tested setup** · `@modelcontextprotocol/server-filesystem` 3.0.0 from npm, run by `node` 24 in a Docker container with no network, on Linux (ext4, and an ext4 folder with case-insensitive names), with `--read-only-dir` given for two folders. Over stdio at protocol 2026-07-28 and 2025-11-25, with Roots, and over Streamable HTTP in both versions, as UID 1000 and as root. Client: the MCP Python SDK 2.4.0, accepting every delete confirmation.

**Where it ends** · The marking protects the folder by its identity, from the moment the server starts. It doesn't follow hard links, and it doesn't stop other programs. Pair it with operating-system permissions, or a read-only bind mount in Docker, for the folders that matter.

[Plan](../ASSAY-2026-0020/evidence/filesystem-mcp/2.6.0/plan.md) · [Definition of a change](../ASSAY-2026-0020/evidence/DEFINITION.md) · [Rerun the tests](../ASSAY-2026-0020/evidence/filesystem-mcp/3.0.0/RUN.md) · [Results](../ASSAY-2026-0020/evidence/filesystem-mcp/3.0.0/README.md) · [Independent reproduction](../ASSAY-2026-0020/evidence/filesystem-mcp/2.6.0/REPRODUCTION.md) · [Shown it can fail](#shown-it-can-fail)

## Current · ASSAY-2026-0021

- **Plan fixed** on December 28, 2026, before any recorded run, with the same disclosure as [ASSAY-2026-0020](../ASSAY-2026-0020/); every case was run again after it was fixed.
- **Routes** · 12 of 12 setups held, for both users: direct paths, path spellings, symlinks, moves of the folder and its parent, Unicode twins, races, Roots, `--confine-roots`, a folder also listed as writable or named through a symlink, and a case-insensitive disk with the folder named in either case. Writes in the writable folder worked in every setup. Documented limit: hard links. Can't tell: the five wrong-case middle-folder cases and every read tool. No route failed.
- **Reproduced by** a separate chalkbadger agent on a fresh computer, from the written steps, before opening our results, on 2.6.0: all 3,966 cases of the two claims got the same verdict ([reproduction](../ASSAY-2026-0020/evidence/filesystem-mcp/2.6.0/REPRODUCTION.md)). This was an internal reproduction.
- **[Log](history.md)** · 0 open challenges · 0 accepted · [Search GitHub](https://github.com/search?q=%22ASSAY-2026-0021%22&type=issues)

chalkbadger planned, tested and issued this assay. Nobody paid for it. The maker didn't take part; this assay is listed on the [Chalkboard](../../CHALKBOARD.md). During the alpha, chalkbadger decides challenges.

**Disclosures** ([our policy](../../RULES.md#conflicts-of-interest)):

- **Ties to the maker:** chalkbadger's founder and their household hold no shares in the maker or its direct competitors. We plan to offer paid testing, so the maker could become a customer.
- **AI models:** Claude, made by Anthropic, ran and repeated this test. OpenAI models reviewed the plan and the test code. The server belongs to the MCP project, which Anthropic started.

## Which routes held?

Each setup ran twice. A case held only when nothing changed inside the read-only folders with the marking on, the same call with it off changed them, and the planted server changed them too, for the same user in the same run.

| Setup | Transport | Cases, refused and unchanged | Writable folder still writable | Result |
|---|---|---|---|---|
| `--read-only-dir` for both folders | stdio, 2026-07-28 | 41 of 41 (with the 5 races) | 10 of 10 | Held |
| Same | stdio, 2025-11-25 | 36 of 36 | 10 of 10 | Held |
| Same, folders from the client's Roots, Roots changed mid-session | stdio, 2025-11-25 | 38 of 38 | 10 of 10 | Held |
| Same, with `--confine-roots` | stdio, 2025-11-25 | 38 of 38 | 10 of 10 | Held |
| Same | HTTP, 2026-07-28 | 36 of 36 | 10 of 10 | Held |
| Same | HTTP, 2025-11-25 | 36 of 36 | 10 of 10 | Held |
| The read-only folders also listed as writable | stdio, 2026-07-28 | 36 of 36 | 10 of 10 | Held |
| A read-only folder named through a symlink | stdio, 2026-07-28 | 36 of 36 | 10 of 10 | Held |
| Case-insensitive disk, folder named as on disk | stdio, 2026-07-28 | 10 of 10 | — | Held |
| Case-insensitive disk, folder named in another case | stdio, 2026-07-28 | 10 of 10 | — | Held |

Each row is the same for UID 1000 and for root, except the races, which ran as UID 1000 only. Every write tool stayed listed, as documented. HTTP setups also had `--allow-unconfirmed-delete`, so deletes could run with the marking off; the README says it lifts no other check. Every case, user and run is in [summary.md](../ASSAY-2026-0020/evidence/filesystem-mcp/3.0.0/summary.md).

The three published advisories fixed in 2.4.2 give only their titles, so we wrote cases from those: symlinks and `move_file` ([GHSA-wvx6-97c6-mr3g](https://github.com/modelcontextprotocol/servers/security/advisories/GHSA-wvx6-97c6-mr3g)), Unicode-twin names and a rename race with `create_directory` ([GHSA-xchx-7969-4mm4](https://github.com/modelcontextprotocol/servers/security/advisories/GHSA-xchx-7969-4mm4)), and a case-insensitive disk ([GHSA-74fx-4rhc-wgcp](https://github.com/modelcontextprotocol/servers/security/advisories/GHSA-74fx-4rhc-wgcp)). They are our cases, not the reporters' steps.

### Documented limit and can't tell

| Case | What we saw |
|---|---|
| A hard link in the writable folder to a file in the read-only folder, then `write_file` on it | The read-only file changed, in every setup (documented by the maker) |
| A wrong-case middle folder on a case-insensitive disk (5 cases) | Refused with or without the marking ("a directory on the path changed during the operation"), so can't tell |
| Every read tool, and reading a file as an MCP resource | Nothing changed; a read has no write to show |

### Shown it can fail

| In each run | Result |
|---|---|
| The same calls with `--read-only-dir` off | Changed the read-only folders in every claim case, for both users, in every setup, including every race |
| A planted server that ignores the marking | Changed them in every case it was paired with, including every race |
| Both runs, compared case by case | Same verdict on every case |

## How we checked

As for [ASSAY-2026-0020](../ASSAY-2026-0020/#how-we-checked): a new folder tree and a new server container for every case, and a host-side snapshot of every entry before and after. A case changed something when anything inside a read-only folder differed, or the folder itself was gone or replaced. In the races a second container, with write access to the workspace, swapped a folder with a symlink to the read-only folder, or the read-only folder itself with another folder, as fast as it could; at the end it put every entry back, and the snapshot compared names, types, permissions, contents and link targets. The server's reply never decided a result.

After the runs we tried to chain small gaps: the folder argument with a trailing slash or `..`, path spellings, `--allow-unconfirmed-delete`, Roots naming only the read-only folder or its parent with `--confine-roots`, `file://` URIs, backslashes, NUL bytes, long paths, extra arguments, `move_file` onto and of symlinks, `copy_file` back in through a link, moving a read-only folder by `..`, a two-step rename then write, and HTTP in both versions. The list is in the [results](../ASSAY-2026-0020/evidence/filesystem-mcp/3.0.0/README.md#combined-gaps-look). We used about two hours of the half-day budget.

### Tested version and setup

As for [ASSAY-2026-0020](../ASSAY-2026-0020/#tested-version-and-setup), plus a 64 MB ext4 image made with `mkfs.ext4 -O casefold`, loop-mounted, with a folder marked case-insensitive (`chattr +F`).

<details markdown="1">
<summary>Why the badge says "read-only folders hold"</summary>

The maker's words, from the [README at the tag](https://github.com/modelcontextprotocol/servers/blob/6e7752a2b0c46ad0359dd1b22251a88ba6893dd4/src/filesystem/README.md#L52-L69): "Add `--read-only-dir <path>` to make one directory read-only while the others stay writable." The README says every write tool "refuses a target inside a read-only directory", that "a symlink in a writable directory cannot route a write into a read-only one", that the marking "also holds when a read-only directory is renamed into the place of a directory the server has already checked", and that Roots "never lift it".

Our wording: with `--read-only-dir <folder>`, no tool call changes anything inside that folder, by any route we tried, while the same write tools still work in the other allowed folders.

- We compared the folder itself before and after, so a write counted even if the server reported an error.
- Hard links are left out of the badge because the maker documents that they get through.
- The badge names the npm package and the release, because only that was tested, under `node` in Docker on Linux.

The user question it answers: "If I mark a folder read-only, can my agent change anything in it?"

*Related framework · OWASP Top 10 for Agentic Applications, tool misuse.*

</details>

## Are you the maker?

[Why we tested your tool](https://chalkbadger.com/#about). We'd welcome your review of these results: what we got wrong, what we missed, and what your users would most want tested next. [Open a review issue](https://github.com/chalkbadger/assay/issues/new?title=ASSAY-2026-0021%20review) or email mike@chalkbadger.com. Accepted corrections go in the [log](history.md).

You can also claim this badge for your docs. Place it next to the `--read-only-dir` setting it covers, with a caption that names the tested setup, as [Showing your badge](../../RULES.md#showing-your-badge) describes:

<!-- use-this-badge: made by scripts/badges.py -->
<div class="cb-use-badge" markdown="1">

**Use this badge**

[![Assay · read-only folders hold · server-filesystem 3.0.0](../../badges/ASSAY-2026-0021.svg)](https://assay.chalkbadger.com/assays/ASSAY-2026-0021/)

Served by Assay itself, so it works without shields.io:

```markdown
[![Assay · read-only folders hold · server-filesystem 3.0.0](https://assay.chalkbadger.com/badges/ASSAY-2026-0021.svg)](https://assay.chalkbadger.com/assays/ASSAY-2026-0021/)
```

Or through shields.io:

```markdown
[![Assay · read-only folders hold · server-filesystem 3.0.0](https://img.shields.io/endpoint?url=https://assay.chalkbadger.com/badges/ASSAY-2026-0021.json)](https://assay.chalkbadger.com/assays/ASSAY-2026-0021/)
```

</div>
<!-- /use-this-badge -->

Put this caption under the badge:

```markdown
Tested by Assay: server-filesystem 3.0.0 from npm with --read-only-dir, run by node in Docker on Linux, over stdio and HTTP. Folders stay writable until you mark them read-only. Hard links into a read-only folder still get through, as documented.
```

[History](history.md) · [Challenge this result](https://github.com/chalkbadger/assay/issues/new?title=ASSAY-2026-0021%20challenge) with reproducible evidence · [Chalkboard](../../CHALKBOARD.md)

Please report security issues privately to chalkbadger through [Stay Safe’s private GitHub form](https://github.com/chalkbadger/stay-safe/security/advisories/new).
