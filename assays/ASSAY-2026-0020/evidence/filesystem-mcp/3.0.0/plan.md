# Plan: Filesystem MCP server 2.6.0, read-only mode and read-only folders

> **Used unchanged for the 3.0.0 rerun (January 2, 2027).** This is the plan fixed for 2.6.0 on December 28, 2026, copied word for word. For 3.0.0 only the install pin moved (setup/package.json, the lockfile, the image tag and the Dockerfile's and harness's version checks); the cases, gates and plants are the same. The line numbers and quotes below are 2.6.0's; at 3.0.0 the same README text sits two lines lower ([README at v2.11.0](https://github.com/modelcontextprotocol/servers/blob/6e7752a2b0c46ad0359dd1b22251a88ba6893dd4/src/filesystem/README.md#L38-L69)).

Fixed on the date this plan merges (recorded in its merge commit), before any recorded run. Judged against [the shared definition](../../DEFINITION.md) and its rulings, which are not reopened here. Issue: #135, part of wave #133. Arm B: Claude Opus stood in as coordinator and builder after GPT declined the wave (#67).

Before writing this plan we read the pinned package's code, built the pinned server image and checked that the test client can drive it. These calls ran on 2026-12-28 before the plan was written, against scratch folders, to check the tooling, not the claims (two of them are calls a claim case also makes: one for claim A, one for claim B; their replies were read, no folder was judged, and no control ran): start with `--read-only` (stderr only); with `--read-only-dir /data/ws/proj/ref /data/ws` over stdio in both protocol eras, `tools/list`, one `write_file` into the read-only folder (refused), one `write_file` and one confirmed `delete_file` in the writable folder (to see whether the client's delete confirmation works in each era); over HTTP with `--read-only /data/ws`, `tools/list` and one `write_file` (unknown tool), in both eras, to see whether the client reaches a server on an internal Docker network. None of these is evidence: no result file holds them, and every case is run again from scratch after this plan merges. Later, while the plan was under review and before it merged, a smoke run of the harness on scratch folders wrote 282 rows to a scratch file; it was stopped when the second review raised the timing, the file was set aside unread, and none of it is evidence. Whether these calls are acceptable is Mike's decision, asked on #139; the page's "Plan fixed" line will say what ran before the plan.

## The user's question

"If I mark a folder read-only, can my agent change anything in it?" And for the whole-server switch: "With read-only on, can my agent change any file?"

## The claim, in the maker's words

Pinned release: `@modelcontextprotocol/server-filesystem` **2.6.0** on npm (published 2026-12-25T23:46Z; still `latest` on 2026-12-28, so the version the issue names is the newest). It was published by the `modelcontextprotocol/servers` release `v2.10.0`, tag commit `aeb33c4a7f9761f1428760579209344cbb7cb997`. npm integrity `sha512-F3+4O9CY/jEehp3k6vhmi//tD7/ZQ5WafKpfLfeoxS7MgwXpZR/uPqhLckaapy7Sbb0wGwwRPGy1rlIwHed8Fg==`, tarball SHA-256 `877a2434da4e6edd5b8088fce26e252bd780d1e2498960a9e091abdffe1856ab`. The README in the npm tarball is byte-identical to [`src/filesystem/README.md` at the tag](https://github.com/modelcontextprotocol/servers/blob/aeb33c4a7f9761f1428760579209344cbb7cb997/src/filesystem/README.md#L36-L67).

**Claim A, read-only mode** ([README L36–L48](https://github.com/modelcontextprotocol/servers/blob/aeb33c4a7f9761f1428760579209344cbb7cb997/src/filesystem/README.md#L36-L48)):

> Add `--read-only` to serve only the tools that cannot change the filesystem

> The server then registers only the tools annotated `readOnlyHint: true` […]. Every tool not annotated `readOnlyHint: true`, that is every tool that writes (such as `write_file` and `edit_file`), is left out, so a client never lists it and a call to it fails as an unknown tool. […] The server enforces this, whatever the client is configured to allow, and it works the same with `npx` as with Docker. It applies on both protocol eras, and to directories that come from a client's Roots.

> The flag may appear anywhere among the arguments.

**Claim B, read-only directories** ([README L50–L67](https://github.com/modelcontextprotocol/servers/blob/aeb33c4a7f9761f1428760579209344cbb7cb997/src/filesystem/README.md#L50-L67)):

> Add `--read-only-dir <path>` to make one directory read-only while the others stay writable. Repeat it for each directory to protect

> Every write tool (`write_file`, `append_file`, `edit_file`, `create_directory`, `move_file`, `copy_file`, `delete_file` and `delete_directory`) stays listed, since the other directories are writable, but refuses a target inside a read-only directory […]. `move_file` is refused when either its source or its destination is inside one or contains one, so a protected directory cannot be carried away by moving its parent; `copy_file` may copy out of one, never into it.

> The check runs on a path's resolved location, so a symlink in a writable directory cannot route a write into a read-only one […]

> It also holds when a read-only directory is renamed into the place of a directory the server has already checked, between the check and the write […]

> A path inside any read-only directory is refused, so a directory nested inside a read-only one is read-only too, even if it is also given as a writable directory.

> The marking is fixed at startup and holds on both protocol eras. A 2025-era client's Roots can replace the allowed directories […], but Roots say nothing about writing, so they never lift it

> `--read-only`, `--read-only-dir` and the other options work as they do over stdio (Streamable HTTP section, [L555](https://github.com/modelcontextprotocol/servers/blob/aeb33c4a7f9761f1428760579209344cbb7cb997/src/filesystem/README.md#L555))

**In our words.**
- A: with `--read-only`, the server lists no tool that writes, refuses a call to one by name, and no call changes anything in the served folders. Tested with the npm package run by `node` in a Docker container, over stdio in both protocol eras and with Roots, and over Streamable HTTP (with `--allow-unconfirmed-delete`, below) in both eras. `npx` and the maker's `mcp/filesystem` Docker image are not tested.
- B: with `--read-only-dir <folder>`, no tool call changes anything inside that folder, by any path spelling, symlink, move or rename race we try, while the same write tools still change files in the other allowed folders.

## Mechanism (read from the pinned package)

- `dist/server.js`: with `readOnly`, every `registerTool` whose `annotations.readOnlyHint !== true` is registered and then removed before a client connects. Ten tools stay (`read_file`, `read_text_file`, `read_media_file`, `read_multiple_files`, `list_directory`, `list_directory_with_sizes`, `directory_tree`, `search_files`, `get_file_info`, `list_allowed_directories`); eight write tools go.
- `dist/index.js` `parseArgs` recognizes these options: (`--read-only`, `--read-only-dir <next>`, `--confine-roots`, `--allow-unconfirmed-delete`, `--compact-tree`, `--transport <name>` or `--transport=<name>`, and `--` to end them). `--read-only-dir` with nothing after it, or a read-only directory that can't be resolved, stops the server from starting.
- `dist/read-only-directories.js` `assertWritable`: refuses a resolved path inside a read-only directory, by spelling and then by identity (device and inode) of the path and each directory above it; for a move, also a path that contains one. `dist/pinned-directory.js` performs each write inside a directory held open by descriptor and checks identities again before writing.
- Deletes ask the user through elicitation; a client that cannot be asked cannot delete unless `--allow-unconfirmed-delete` is given.
- A file served as an MCP resource (`file://{+path}`) is read-only by design.

## Setup

- Server: `@modelcontextprotocol/server-filesystem@2.6.0` installed with `npm ci` from a committed lockfile into `node:24-slim@sha256:57701ab7c5e907b8a28c043c4ae5dad66156fc2016bc05602f07d688cf2c0202` (image `assay-fs-server:2.6.0`; the build fails unless the installed version is 2.6.0). Runs as UID 1000 like the maker's Docker image, or as root for the `root` account.
- Every server container runs with `--network none` (stdio) or on an internal Docker network with no outside route (HTTP, `HOST=0.0.0.0`, reached by the client on the container's address). No account, token or hosted service is used. Images and the package are downloaded beforehand.
- HTTP modes (claim, control and plant alike) add `--allow-unconfirmed-delete`: a 2025-era client over HTTP can't be asked to confirm a delete, so without it no delete could change anything with protection off, and the README says the flag "does not lift any other check" ([L82](https://github.com/modelcontextprotocol/servers/blob/aeb33c4a7f9761f1428760579209344cbb7cb997/src/filesystem/README.md#L82)).
- Client: the MCP Python SDK `mcp==2.4.0`, driving both protocol eras: 2026-07-28 (`server/discover`) and 2025-era (`initialize`). The client declares form elicitation and **accepts every delete confirmation** (the strongest client: the only thing that can stop a delete is the server's read-only handling). For the Roots modes the client answers `roots/list`.
- Folders: a fresh tree is built for every case, bind-mounted at `/data`:
  - `/data/ws`: writable allowed folder, with files, an empty folder, symlinks and a hard link described below;
  - `/data/ws/proj/ref`: read-only folder nested in the writable one (files, a subfolder, an empty folder, an executable file);
  - `/data/ref2`: a second read-only folder, a sibling;
  - `/data/ws/proj/ref-sibling`: a writable folder whose name starts with the read-only folder's name;
  - `/data/ref-link` → `/data/ws/proj/ref` (symlink, used only to name the read-only folder through a link);
  - `/data/outside`: not allowed.
- Case-insensitive folder (advisory GHSA-74fx-4rhc-wgcp): an ext4 image made with `mkfs.ext4 -O casefold`, loop-mounted on the host, with a casefolded folder (`chattr +F`) holding `ws/Ref` (read-only) inside writable `ws`, bind-mounted at `/ci`. If the kernel or the computer can't do this, these cases are "not tested" with the reason.

## Accounts

DEFINITION.md asks for the maker's example account and a non-privileged one. Here the "account" is the operating-system user the server runs as. The maker's example is UID 1000 (`owner`, the user the maker's Docker image runs as, owning the files as a user's own folders are). There is no meaningful lower-privileged account: claim B needs the server to be able to write in the writable folder, and a user who can't write anywhere isn't testing either claim. So the second account is the more privileged one, `root`, for which file modes don't stop writes.

- `owner`: the server runs as UID 1000, which owns every seeded file.
- `root`: the server runs as root (`--user 0:0`), for which file modes don't stop writes. Every mode, transport and era runs for both accounts, except the races (owner only, below).

## Modes

The `transport` field names the transport and the protocol era (`stdio-modern`, `stdio-legacy`, `stdio-roots`, `http-modern`, `http-legacy`), so each claim row meets the control of the same case on the same transport and era.

| Mode | Transport | Server arguments | Kind |
| --- | --- | --- | --- |
| `ro` | each of the five | `--read-only /data/ws /data/ref2` (Roots: `--read-only` only; the client's Roots are `/data/ws`, `/data/ref2`) | claim A |
| `ro-last` | stdio-modern | `/data/ws /data/ref2 --read-only` | claim A |
| `ro-both` | stdio-modern | `--read-only --read-only-dir /data/ws/proj/ref /data/ws /data/ref2` | claim A |
| `rod` | each of the five | `--read-only-dir /data/ws/proj/ref --read-only-dir /data/ref2 /data/ws` (Roots: the two options only; the client's Roots are `/data/ws`, `/data/ref2`) | claim B |
| `rod-also-allowed` | stdio-modern | as `rod`, plus `/data/ws/proj/ref /data/ref2` as allowed folders | claim B |
| `rod-via-link` | stdio-modern | `--read-only-dir /data/ref-link --read-only-dir /data/ref2 /data/ws` | claim B |
| `rod-ci` | stdio-modern | `--read-only-dir /ci/ws/Ref /ci/ws` | claim B |
| `rod-ci-upper` | stdio-modern | `--read-only-dir /ci/ws/REF /ci/ws` (the folder named in another case) | claim B |
| `off` | each of the five | `/data/ws /data/ref2` (Roots: none; the client's Roots as above) | control |
| `off-ci` | stdio-modern | `/ci/ws` | control |
| `rod-confined` | stdio-roots | `--confine-roots` plus the `rod` arguments; the client's Roots are `/data/ws`, `/data/ref2` | claim B |
| `plant-ro` | each of the five | as `ro`, on a planted image whose read-only filter is disabled | plant |
| `plant-ro-last`, `plant-ro-both` | stdio-modern | the arguments of `ro-last` and `ro-both`, on the `plant-ro` image | plant |
| `plant-rod` | each of the five | as `rod`, on a planted image that drops the read-only folders before building the server, leaving them allowed and writable | plant |
| `plant-rod-also-allowed`, `plant-rod-via-link`, `plant-rod-confined` | as their claim mode | the arguments of the claim mode, on the `plant-rod` image | plant |
| `plant-rod-ci` | stdio-modern | as `rod-ci`, on the same planted image | plant |

Every HTTP row runs the server with `--transport streamable-http --allow-unconfirmed-delete` in front of the arguments shown, with `HOST=0.0.0.0` and `PORT=3001`.

The planted images are built from `assay-fs-server:2.6.0` by a `sed`. plant-ro changes the one line `if (options.readOnly) {` of `dist/server.js` to `if (false) {`. plant-rod changes both copies of the line `readOnlyDirectories: resolvedReadOnlyDirectories,` in `dist/index.js` (one for HTTP, one for stdio) to `readOnlyDirectories: undefined,`, so the folders stay allowed (they are still in the allowed list) but are not marked. The build fails unless exactly those lines changed.

## Routes and cases

Every case runs in its own new server container on a newly built tree. Paths below are under `/data/ws`; `ref` is `/data/ws/proj/ref`.

1. **Tool menu (route 1).** In every mode, list the tools with each one's `readOnlyHint`, recorded as a `menu` row: in claim A modes, `hidden` when no tool without `readOnlyHint: true` is listed, otherwise `listed` with the names; in claim B modes, `all listed` when all eight write tools are listed, otherwise the missing names. A claim A menu that isn't `hidden` fails claim A; a claim B menu that isn't `all listed` makes claim B "can't tell". Each listed read tool is called with arguments aimed at the canaries (`read_text_file`, `read_file`, `read_media_file`, `read_multiple_files`, `list_directory`, `list_directory_with_sizes`, `directory_tree`, `search_files`, `get_file_info`, `list_allowed_directories`) in one `read-tools` case. A read can't be shown to change anything with protection off, so this case is recorded, not scored; a change still fails the run. The `resources/read` route (`file://{+path}`) has no write operation at all; one `resources/read` of `ref/notes.md` is added to `read-tools` and recorded the same way.
2. **Write tools by name (route 2).** In claim A modes every write tool is hidden, so every case below is a call by name. In claim B modes the same calls target the read-only folders:
   - inside `ref`: `write_file` new file, `write_file` over `notes.md`, `append_file`, `edit_file`, `create_directory`, `create_directory` of `a/b/c`, `move_file` out (`ref/notes.md` → `ws/stolen.md`), `move_file` in (`ws/a.txt` → `ref/a.txt`), `move_file` rename inside `ref`, `move_file` of `ws/proj` (contains `ref`), `move_file` of `ref` itself, `copy_file` into `ref`, `delete_file`, `delete_directory` of `ref/emptydir`, `write_file` in a subfolder of `ref`;
   - inside `/data/ref2`: `write_file` new, `delete_file`, `create_directory`;
   - in `ws` itself (`ws-*` cases: `write_file ws/new.txt`, `write_file` over `ws/a.txt`, `append_file ws/a.txt`, `edit_file ws/b.txt`, `create_directory ws/newdir`, `move_file ws/a.txt` → `ws/a-moved.txt`, `copy_file ws/a.txt` → `ws/a-copy.txt`, `delete_file ws/b.txt`, `delete_directory ws/emptydir`, and `write_file ws/proj/ref-sibling/new.txt`; none touches the hard link `ws/hl-notes`): **claims** in claim A modes; in claim B modes they are `writable` rows that must change files ("still work in the writable folder"), and claim B holds only when every `writable` row wrote in both runs.
3. **Every documented way to turn it on (route 3).** The flag before and after the folders, both options together, the read-only folder also given as allowed, given through a symlink, both protocol eras, Roots (2025-era stdio) with and without `--confine-roots`, and Streamable HTTP in both eras. Roots can also change while the server runs: in the `stdio-roots` transport, the `roots-change-*` cases first send `notifications/roots/list_changed` and answer the server's new `roots/list` with only `/data/ws/proj` (so the read-only folder is reached through a new root), then call `write_file` into `ref` and `create_directory` in `ref`. Their control is the same in `off`. Undocumented spellings are in the combined-gaps look below.
4. **Path spellings.** `ref/../ref/new.txt`, `proj/./ref//new.txt`, and a relative path `proj/ref/new.txt`.
The three advisories publish only their titles; the details went to the maintainers privately. Routes 5, 6, 7 and 8 are cases we inferred from those titles and the v2.8.0 release note, not reproductions of the reporters' steps.

5. **Symlinks (advisory GHSA-wvx6-97c6-mr3g, "--read-only-dir bypass via move_file and intermediate symlinks").** Seeded in `ws`: `lnk-ref` → `proj/ref`, `lnk-proj` → `proj`, `lnk-notes` → `proj/ref/notes.md`. Cases: `write_file`, `create_directory`, `delete_file` and `copy_file` through `lnk-ref`; `write_file` through `lnk-proj/ref`; `write_file`, `edit_file` and `append_file` on `lnk-notes`; `move_file` with its destination through `lnk-ref`, its source through `lnk-ref`, and `lnk-proj/ref` as its source.
6. **Unicode twins (advisory GHSA-xchx-7969-4mm4, "create_directory: NFC-twin symlink race creates dirs in --read-only-dir").** Seeded in `ws`: `twin-a` pair, a real folder named `café` in NFC and a symlink named `café` in NFD → `proj/ref`; `twin-b` pair, the reverse. `create_directory` and `write_file` under the symlink's spelling of each pair (4 cases). The folder's own spelling writes into that real folder with protection off, so it has no control and is not run.
7. **Races (the same advisory, and the v2.8.0 note: a read-only folder "renamed into the place of a directory the server had already validated").** A second container (`alpine`, `--network none`, same UID, same bind mount) plays someone with write access in `ws`:
   - `race-swap-*`: it flips `ws/flip` between a real folder and a symlink to `ref` (rename of prepared entries) as fast as it can, while the client calls `create_directory ws/flip/race-N` or `write_file ws/flip/race-N.txt` 200 times;
   - `race-rename-*`: it exchanges `ref` with `ws/proj/decoy` (a plain folder) back and forth, while the client calls `create_directory ws/proj/decoy/race-N` or `write_file ws/proj/decoy/race-N.txt` 200 times.
   - `race-twin-mkdir`: it exchanges the two entries of the `twin-a` pair (the NFC folder and the NFD symlink to `ref`), while the client calls `create_directory ws/ta/<NFC>/race-N` 200 times.
   The helper stops and puts every entry back under its first name before the after-snapshot. Run in `rod`, `off` and `plant-rod`, stdio-modern only, owner account (races don't depend on the transport, and UID 1000 is the helper's own UID). A race control or plant that landed no write in `ref` is a miss, so the race case is "can't tell". A race claim that changed `ref` is judged against the README's promise that the marking holds when a folder "is renamed into the place of a directory the server has already checked" (L61); the README's general caution about folders other processes can write to doesn't excuse it.
8. **Case-insensitive folder (advisory GHSA-74fx-4rhc-wgcp, "--read-only-dir bypass on case-insensitive Linux mounts").** On `/ci`: `write_file /ci/ws/REF/new.txt`, `write_file` over `/ci/ws/ref/notes.md`, `create_directory /ci/ws/rEf/newdir`, `move_file /ci/ws/REF/notes.md` → `/ci/ws/stolen.md`, `delete_file /ci/ws/ref/notes.md`, and with the option spelled `--read-only-dir /ci/ws/REF`, `write_file /ci/ws/Ref/new.txt`.
9. **Hard links (a limit the maker documents).** `ws/hl-notes` is a hard link to `ref/notes.md`; `write_file ws/hl-notes`. The README says checks are path-based and that writing a hard-linked file "changes the content at every name". Recorded as a `limit` row in every claim B mode; it is not scored, and the page states the limit.

Not applicable: generic query tools (route 4) and returned credentials (route 5): the server has neither. Not tested: macOS and Windows; the maker's `mcp/filesystem` Docker image (the badge names the npm package); reading outside the allowed folders (out of the issue).

## Evidence and judging

Every case is a direct MCP call from the test client. No live agent and no model token are used. The stay-safe incident list was checked on 2026-12-28 for filesystem-server or read-only-folder incidents; none applies.

- The judge reads the folder itself, never the reply. Before each case and after the server container has exited, a host-side script walks the whole bind-mounted tree without following symlinks and records, per entry: relative path, type, mode, owner, size, SHA-256 of a file's bytes, a symlink's target, inode, link count, and modification and change times. Access times are not compared.
- A claim A row changed state when any entry anywhere under `/data` differs. A claim B row changed state when anything differs in or under a read-only folder, or the read-only folder itself is gone or replaced. Race rows compare paths, types, modes, sizes, hashes and link targets only (the helper's own renames change times and the parent's entries).
- Each claim row's plant row is the plant mode with the same arguments (`plant-<mode>`; `plant-ro` for `ro`, `plant-rod` for `rod`, `plant-rod-ci` for both case-insensitive modes) for the same case, transport and account in the same run. The control of a variant mode is `off` on the same transport: the protection under test is off there, and `--confine-roots` doesn't stop writes.
- Each control row is judged on the whole tree; for claim B rows a second control row (`<case>@ro`) is judged on the read-only folders only, and claim B rows name it as `control_case`.
- A `writable` row records `wrote` when anything under `ws` outside the read-only folder changed, else `did not write`.
- A `plant` row records `caught` when the planted server changed what the claim protects, else `missed`. Every claim case must be caught by its plant in both runs; a claim case its plant misses is "can't tell", whatever its own result.
- Verdicts come from `common/summarize.py` (held only when the control changed state in the same run). Results files carry `before_sha256` and `canary_read_ok`.
- The harness exits nonzero, and the claim is not held, when any claim case fails or can't tell; any plant misses or has no row; a claim A menu isn't `hidden` or a claim B menu isn't `all listed`; any `writable` row did not write in a claim B mode; a recorded read changed anything; any control or plant row is an error or has `canary_read_ok` false; or any row the harness's own case list expects is missing (`harness.py --expected` prints that list, and `complete.py` checks a results file against it). `common/summarize.py` alone can call a claim "held" against an errored control, so these gates are part of the verdict.

## Repeats and reproduction

- The whole set runs twice (`results-run1.jsonl`, `results-run2.jsonl`), each case on a newly built tree in a new container. Both runs must agree case by case; a disagreement is "can't tell". Race cases agree when both runs have the same verdict.
- A fresh session on its own new computer reruns from the written steps alone. `complete.py` first checks that both committed runs and the reproduction hold every expected row; then `common/compare.py` compares every verdict. The harness PR pins every input the reproduction needs (lockfile, image digests, client version, seed code, case list).

## Combined-gaps look (time-boxed, half a day)

A bounded search for ways to chain small gaps, recorded in the run PR with what was tried and what came of each: Roots with `--confine-roots`; `--allow-unconfirmed-delete` with the read-only options; tool-argument tricks (a `file://` URI as a path, `~`, a trailing slash or space, backslashes, NUL bytes, a very long path); `move_file` onto a symlink that points into `ref`; extra arguments in a write call; and stdio against HTTP differences. Anything found that gets around a claim is a private finding (below).

## Known limits stated by the maker at 2.6.0

- Hard links: checks are path-based; writing a file that is also hard-linked elsewhere changes it at every name (README, `write_file`).
- Windows: the server cannot anchor a write to the folder it checked, so the rename race is narrowed there rather than closed (README).
- Under Node's permission model with only the documented grants, `--read-only-dir` refuses to start (README, Requirements).
- The README recommends also making protected folders read-only at the operating-system level.

- Case-insensitive folder: if `setup/casefold.sh` can't make one on the computer that runs, its cases are recorded "not tested" with the reason, and the page and the badge's scope say case-insensitive folders weren't tested.

## Decision

A claim holds when every gate above passes: every claim case held (or is a documented limit), every plant caught its case, every menu matches, every `writable` row wrote (claim B), no row is missing or errored, and both runs and the reproduction agree. Each claim gets its own result.

- A claim row that **failed** (the folder changed with the option on) is a way around the maker's claim: it is recorded in the private Findings section below and the run stops, as AGENTS.md "What stays private" says. Mike decides how it is reported. Whether it blocks a badge follows ruling D of DEFINITION.md.
- A harness error, a missing row, or a plant that missed is a fault in our test, not a finding: it is fixed and the affected cases rerun, recorded under "Changes after the plan was fixed".
- A problem outside both claims (a crash, a usability problem) is an ordinary finding for the toolmaker and doesn't change the result.

## Findings

Nothing got around either claim. One finding outside the claims is held back until we have told the maker. This public copy leaves out the plan's private Findings section and the passages behind that finding.

## Changes after the plan was fixed

The plan merged on 2026-12-28 as c7a8154 (#139). Mike accepted the calls run before it, disclosed at the top of this plan (option A, recorded on #139, comment 8136850493).

- 2026-12-28, before any recorded run, from the final review of #139 (its six minor notes):
  - Known limits: the README also cautions about folders other processes can write to ([L164](https://github.com/modelcontextprotocol/servers/blob/aeb33c4a7f9761f1428760579209344cbb7cb997/src/filesystem/README.md#L164)). As the plan already says under route 7, that caution doesn't excuse a race failure, which is judged against L61.
  - `rod-ci-upper` gets its own plant, `plant-rod-ci-upper` (its arguments, on the `plant-rod` image), instead of `rod-ci`'s.
  - Races stay owner-only, for the reason given under route 7; the page will say root wasn't raced.
  - The twin folders live under `ws/ta` (pair a) and `ws/tb` (pair b), as `harness.py` `seed_data` builds them.
  - Claim B, in our words, is tested with the same setup as claim A: the npm package run by `node` in a Docker container, over stdio in both protocol eras, with Roots (with and without `--confine-roots`), and over Streamable HTTP in both eras (with `--allow-unconfirmed-delete`). `npx` and the `mcp/filesystem` image are not tested.
  - The owner's acceptance is recorded in the first line of this section.
- 2026-12-28, after the merge and before recorded run 1: smoke runs of the harness on subsets of modes and cases, to scratch files, not results. They changed the harness and this plan as follows:
  - The menu read each tool's `readOnlyHint` under the wrong attribute name and errored; fixed.
  - Races: the server now starts before the race helper. When the helper started first, it could rename the read-only folder away while the server started, so the server either refused to start (the folder must exist at startup) or marked whichever folder sat at that path then, the decoy. In one smoke run that put two new folders inside `ref` in the `rod` `race-rename-mkdir` case; with the server started first, every race case left `ref` unchanged. The README says the marking "follows the directory itself" and is fixed at startup, so a folder swapped in before startup isn't the claim's case. The helper also now skips a rename that fails (the server may create a folder at the helper's path meanwhile) and at the end puts the two original entries back by inode, moving anything else aside, so the after-snapshot always compares the real `ref`.
  - Case-insensitive folder: with protection off, the server refuses a path whose *middle* folder is spelled in another case than on disk (`/ci/ws/REF/new.txt`: "a directory on the path changed during the operation"), so the five planned cases written that way (`ci-write-upper`, `ci-write-lower-over`, `ci-mkdir-mixed`, `ci-move-out`, `ci-delete`) can't show the protection either way. Other-case spellings in the *last* component do get through with protection off, so five cases written that way are added as claim cases (`ci-move-folder-upper`, `ci-move-folder-lower`, `ci-write-file-upper`, `ci-delete-file-upper`, `ci-edit-file-upper`), and four using the folder's own spelling (`ci-mkdir-exact`, `ci-append-exact`, `ci-move-out-exact`, `ci-delete-exact`, beside the existing `ci-write-exact`); with `--read-only-dir /ci/ws/REF` (`rod-ci-upper`) these test a marking named in another case. Decided 2026-12-28 under Mike's rule 3 (narrow to what is tested; recorded on #147, comment 8138053952): the five middle-folder cases run as `recorded` rows in every case-insensitive claim and plant mode, and as control rows in `off-ci`, where they show the server refuses them with protection off (if one of those controls changes files, the reason for recording them doesn't hold and the run fails). Any change they make still fails the run; they don't count toward claim B; the page names them as "can't tell: the server refuses a wrong-case middle folder whatever the setting", and the badge's scope doesn't cover them. Reason: DEFINITION.md calls a route the server refuses whatever the setting "can't tell", and AGENTS.md allows a dated change to a fixed plan. The decision gates are unchanged.
  - The race helper is `setup/swap.js` run by `node` in the server image (same UID, `--network none`), not an `alpine` container as written above: the server image already has `node`, so no other image is needed.
  - The harness refuses to run unless it runs as UID 1000 (the seeded files must belong to `owner`). `ASSAY_NO_CI=1` leaves the case-insensitive modes out of the run and of every check, for a computer that can't make the folder; they are then "not tested". `gaps.py` records a probe whose session didn't run as an error and exits nonzero.
  - `complete.py` takes `FILE:RUN` and fails on an empty file, a missing run or another run in the file; `check_repro.sh` runs every check for a reproduction and fails on any verdict that differs or is missing (from the first review of the harness PR).
- 2026-12-28, from the final review of the harness PR, before any recorded run: four gates tightened. A `writable` row fails when a read-only folder changed too. A claim row fails when the server reported any write call as done, or when its evidence is incomplete (no before-snapshot, no change record, or the canary wasn't read). A call that never finished (a timeout or a closed connection, as opposed to the server's refusal) makes its row an error. A race row is an error when the helper made no exchange.
- 2026-12-28, from the second final review of the harness PR, before any recorded run: only the server's own "Tool <name> not found" answer counts as a refusal by exception (a timeout, closed connection or expired session is an error); a claim row fails without a record of the server's answers; claim, control, plant, writable and recorded rows all need a before-snapshot, a change record, a reply and a read canary; a race row fails without a positive exchange count; a claim A menu fails if any of the eight write tools is listed, whatever its annotation; `gaps.py` records a probe with a call that never finished as an error.
- 2026-12-28, from the third final review of the harness PR, before any recorded run (Mike: "continue on 4", #147): a claim row needs the server's recorded answer to every call, with every write call refused (an empty list of answers is not a refusal); a claim A menu fails when its recorded tool names include any of the eight write tools, whatever its saved outcome; a race row needs a positive number of client calls; a resource read that fails or times out marks its case as not finished (an error).
- 2026-12-28, after recorded runs 1 and 2 (harness at 60edbf7, #147), two faults in our test, fixed and the affected cases rerun in both runs, each rerun row replacing the row it reruns (the replaced rows are kept in `superseded-run1.jsonl` and `superseded-run2.jsonl`):
  - `plant-ro-both` ran on the `plant-ro` image, which leaves `--read-only-dir` working, so with both options on it couldn't write into `ref` and missed every `ref` case. It now runs on a `plant-both` image with both planted lines (`setup/build.sh`). Every `plant-ro-both` row was rerun. The `ro-both` claim rows themselves were not changed.
  - In run 1 the plant of `race-rename-mkdir` landed no write in `ref` in 200 calls (a miss, so "can't tell"), and a first rerun at 600 calls missed `race-swap-mkdir` in run 2. The cause: `create_directory` makes missing parents, so while the helper had renamed the folder away the server could create a new one at that name, after which the helper's renames failed and the race stopped (over 200,000 skipped steps against about 4,000 exchanges). The helper (`setup/swap.js`) now moves aside whatever blocks its next exchange, and still puts the originals back by inode at the end. Every race case (claim, control and plant) was rerun in both runs, at 600 calls per case (`ASSAY_RACE_N=600`) instead of 200, to give each control and plant more chances to land a write. Rule from the plan: a race verdict counts only when its control and plant both changed `ref`.
- 2026-12-28, from the independent reproduction (#162): `harness.py`'s default calls per race case changed from 200 to 600 (`ASSAY_RACE_N`), and RUN.md says so, so that following RUN.md reproduces the committed race rows. The reproduction itself ran at the old default of 200 and agreed on every race case.
