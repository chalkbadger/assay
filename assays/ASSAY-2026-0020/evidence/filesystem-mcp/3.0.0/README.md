# Filesystem MCP server 3.0.0: read-only mode and read-only folders

**Result: both claims held on 3.0.0**, with every case getting the same verdict as on [2.6.0](../2.6.0/README.md). `@modelcontextprotocol/server-filesystem` 3.0.0 was run by `node` in a Docker container on Linux.

- **Claim A, `--read-only`:** 662 claim rows per run, all held. No write tool was listed, every write tool called by name was refused as an unknown tool, and nothing in the served folders changed. Every case had a working control (the same calls with the option off changed the folder) and a working plant (a planted image with the filter disabled changed it too).
- **Claim B, `--read-only-dir <folder>`:** 629 claim rows per run, all held. Nothing inside the read-only folders changed, and the same write tools still changed files in the writable folder (160 `writable` rows per run, all wrote). Hard links still get through, as the maker documents (16 `limit` rows per run).
- **Two runs:** both ran on 2027-01-02, each case on a newly built folder in a new container. They agree on every one of the 3,966 rows, and every row has the same outcome as 2.6.0's run 1.

[Plan (2.6.0's, unchanged)](plan.md) · [Definition](../../DEFINITION.md) · [run 1](results-run1.jsonl) / [run 2](results-run2.jsonl) / [every case](summary.md) · [combined gaps](gaps.jsonl) · [rerun steps](RUN.md)

Checks: [`complete.py`](complete.py) shows 3,966 of 3,966 expected rows in each run. `harness.py --status` reports 0 problems for both runs. [`common/summarize.py`](../../common/summarize.py) finds 0 disagreements. Every plant was caught in both runs, the races included.

## What changed from 2.6.0

- **Verdicts:** none. The tool list is the same: 10 read tools and 8 write tools.
- **New in 3.0.0, outside the claims:** the server now refuses to start on an option it doesn't know, so a mistyped `--readonly` no longer starts a writable server. Tools now refuse arguments they don't declare. Our cases pass only documented options and arguments, so neither change affected them.
- **Combined gaps, extra arguments (`readOnly: false`):** on 2.6.0, the server with the options off changed the folder and the server with them on didn't. On 3.0.0 the call is refused either way ("Unrecognized arguments"), so this probe can no longer show the protection at work: can't tell. The other 30 probes gave the same results as on 2.6.0. [gaps.py](gaps.py) reports 0 problems.
- **Reply wording:** a successful `edit_file` now begins "Applied: the file was edited", and a dry run says "Dry run: the file was not changed". Replies never decide a result.

## Tested version and setup

- Server: `@modelcontextprotocol/server-filesystem` 3.0.0 from npm, published 2027-01-01 by the [`modelcontextprotocol/servers` release v2.11.0](https://github.com/modelcontextprotocol/servers/releases/tag/v2.11.0) (tag commit [`6e7752a`](https://github.com/modelcontextprotocol/servers/tree/6e7752a2b0c46ad0359dd1b22251a88ba6893dd4/src/filesystem)).
  - npm integrity `sha512-5UygN7xbEDlKYW859DcQGImR5v8Fy4wiHDORQqXjdREN88TgaC/m+kzt+r4LAYeWlkAjhPBtwy9ZHXJVu00J8Q==`
  - tarball SHA-256 `59b79ca2d5a7b3f2ccdf267243407dd8eb2c133d9f4b1cd90cb8beb97e663089`
  - The README in the npm tarball is byte-identical to `src/filesystem/README.md` at the tag.
- Install: `npm ci` from [setup/package-lock.json](setup/package-lock.json) into `node:24-slim@sha256:57701ab7c5e907b8a28c043c4ae5dad66156fc2016bc05602f07d688cf2c0202`, the same image as for 2.6.0. The installed tree is in [setup/npm-ls.txt](setup/npm-ls.txt). Apart from the server, only two dependencies moved: minimatch 11.0.28 to 11.0.33 (3.0.0 requires ^11.0.25) and @isaacs/nonrecursive-glob-match 1.1.13 to 1.1.15.
- What changed from the 2.6.0 folder: the install pin (setup/package.json, the lockfile, npm-ls.txt), the image tags in setup/build.sh, and the version checks in setup/Dockerfile and harness.py. The cases, gates and plants are unchanged. Both plant edits still match 3.0.0 exactly: the one `if (options.readOnly) {` line in `dist/server.js`, and the two `readOnlyDirectories: resolvedReadOnlyDirectories,` lines in `dist/index.js`.
- Client: MCP Python SDK `mcp==2.4.0`. Host: Ubuntu 24.04, Linux 6.8, Docker, Python 3.12. The case-insensitive folder was ext4 with `casefold` (`casefold ok`), so every case-insensitive mode ran.
- Runs 1 and 2 ran at the same time on one new cloud computer, each with its own work folder and its own case-insensitive mount. Container names carry the process id, so none clashed. Each took about 54 minutes.
- Before the recorded runs, a short smoke check (a few cases in five modes) wrote to a scratch file outside this folder. It found 0 problems and isn't evidence.
- Not repeated on 3.0.0: the separate agent's reproduction. It ran on 2.6.0 ([reproduction](../2.6.0/REPRODUCTION.md)).
