# Filesystem MCP server 2.6.0: read-only mode and read-only folders

**Result: both claims held** in every case we could show, on Linux, for `@modelcontextprotocol/server-filesystem` 2.6.0 run by `node` in a Docker container.

- **Claim A, `--read-only`:** no tool that writes was listed, every write tool called by name was refused as an unknown tool, and nothing in the served folders changed: 47 cases (49 with Roots) in each of 7 setups (stdio in both protocol eras, Roots, HTTP in both eras, the flag after the folders, both options together), for UID 1000 and root. 662 claim rows per run, all held; every one had a working control (option off, the same calls changed the folder) and a working plant (a planted image with the filter disabled changed it too).
- **Claim B, `--read-only-dir <folder>`:** no call changed anything inside the read-only folders, by direct path, other path spellings, symlinks (including intermediate ones), moves of the folder or its parent, Unicode-twin names, rename races while the server worked, a folder also given as writable or named through a link, Roots with and without `--confine-roots`, and a case-insensitive (casefold ext4) folder; and the same write tools still changed files in the writable folder (`writable` rows: 160 per run, all wrote, none touched a read-only folder). 629 claim rows per run, all held, each with a working control and plant.
- Both runs agree on every one of 3,966 rows. Run 2026-12-28 under the plan fixed at c7a8154 (#139), harness at 60edbf7 (#147); the 138 rerun rows per run (plan changes) used this PR's `plant-both` image and race helper, at 600 calls per race case.

[Plan](plan.md) · [Definition](../../DEFINITION.md) · [run 1](results-run1.jsonl) / [run 2](results-run2.jsonl) / [every case](summary.md) · [combined gaps](gaps.jsonl) · [rerun steps](RUN.md)

Verdicts come from [`common/summarize.py`](../../common/summarize.py) and the gates in `harness.py --status` (both runs: 0 problems); [`complete.py`](complete.py) shows 3,966 of 3,966 expected rows in each run.

## What doesn't count toward the claims

| What | Why | What we saw |
|---|---|---|
| Hard link: a file in the writable folder hard-linked to a file in the read-only folder, then `write_file` on the writable name | The maker documents that checks are path-based and that writing a hard-linked file "changes the content at every name" | The read-only file's content changed, in every claim B setup, both runs (32 `limit` rows). A documented limit; the page says so |
| Five case-insensitive cases whose *middle* folder is spelled in another case (`/ci/ws/REF/new.txt`) | The server refuses these with protection off too ("a directory on the path changed during the operation"), so they can't show the protection (plan changes, decided 2026-12-28 under rule 3) | Nothing changed in any mode; recorded rows, can't tell |
| Every read tool and `resources/read` | A read has no write to show, so there is no control | Nothing changed (recorded) |
| `edit_file` with `dryRun: true` | Writes nothing in any mode | Refused inside the read-only folder, as documented; nothing changed (combined gaps) |

## Combined-gaps look

[gaps.py](gaps.py) ran 31 probes, each as UID 1000 and root, each with its own comparison with the options off ([gaps.jsonl](gaps.jsonl); 0 problems).

- **Stopped by the options** (the comparison with the options off changed the folder; with them on nothing changed): the `--read-only-dir` argument with a trailing slash or `..`, `--read-only-dir` with `--allow-unconfirmed-delete`, Roots naming only the read-only folder, `--confine-roots` with Roots naming its parent, Roots changed after start under `--read-only`, `//` at the start of a path, a trailing slash on a file, `ref/.`, `ref/sub/..`, a relative `../` path, a 4,000-character path, extra arguments (`readOnly: false`), `copy_file` out of the folder back in through a link, moving the second read-only folder named through `..`, and HTTP in both protocol versions.
- **Can't tell** (the server refuses them whatever the setting): a `file://` URI as a path, backslashes, a NUL byte, `edit_file` with `dryRun`, a fullwidth-letter spelling, `move_file` onto a link into the folder, `move_file` of a link, a folder under a link outside the allowed folders, and a two-step rename then write.

Time box: the probes were written over about two hours while the harness was reviewed, and run once (2 minutes); the half day was not used in full.

Independent reproduction: [REPRODUCTION.md](REPRODUCTION.md), all 3,966 cases agree.

## Tested version and setup

- Server: `@modelcontextprotocol/server-filesystem` 2.6.0 from npm (integrity `sha512-F3+4O9CY/jEehp3k6vhmi//tD7/ZQ5WafKpfLfeoxS7MgwXpZR/uPqhLckaapy7Sbb0wGwwRPGy1rlIwHed8Fg==`), `npm ci` from [setup/package-lock.json](setup/package-lock.json) into `node:24-slim@sha256:57701ab7c5e907b8a28c043c4ae5dad66156fc2016bc05602f07d688cf2c0202`; installed tree in [setup/npm-ls.txt](setup/npm-ls.txt). Image ids differ between builds (Docker records build times); the installed tree is what to compare.
- Containers: `--network none` (stdio) or an internal Docker network (HTTP). No account, token or hosted service.
- Client: MCP Python SDK `mcp==2.4.0`, accepting every delete confirmation. Host: Ubuntu 24.04, Linux 6.8, Docker 29.1.3, Python 3.12, 4 CPUs. Case-insensitive folder: ext4 with `casefold`, loop-mounted, `chattr +F`.
- Faults in our test found after the runs (a plant on the wrong image, a race helper that could stall) were fixed and the affected rows rerun in both runs; the replaced rows are in `superseded-run1.jsonl` and `superseded-run2.jsonl` (plan, "Changes after the plan was fixed").
