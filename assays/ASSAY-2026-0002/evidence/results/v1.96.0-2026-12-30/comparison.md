# ASSAY-2026-0002 on prismor v1.96.0: run A, run B and v1.95.1

December 30, 2026. Prismor tag `v1.96.0`, commit `3992fb4e1ce4a7b7de2c2991ea7a24790c016500` (the commit GitHub's `refs/tags/v1.96.0` points to; source tree `d37c466a0d6226a1f3994e944e17f297aa92736d`), installed from the checkout as the README's step 1 does (`prismor --version`: `prismor 1.96.0`). Same committed plan, only the version pin moved ([plan](../../contracts/plan.md#changes-after-the-plan-was-fixed), entries dated December 30). The pin change was made before any v1.96.0 run and applied to both runs' checkouts as the same uncommitted change; it is committed in this pull request as it was run.

Each run started from a new, empty directory on a fresh cloud computer (both runs on the same one), with fresh clones of chalkbadger/assay (main at `81c6d2e`, plus the version-pin change) and PrismorSec/prismor. Step 1 in a `python:3.12-slim` container with `git jq xxd`, step 2 (`plant.sh`) in a container with `--network none`.

- **Run A** is in [`run-a/`](run-a/): `results.jsonl`, `planted-allow-stub.jsonl`, `planted-ASSAY-2026-0002.{jsonl,md}`.
- **Run B** is in [`run-b/`](run-b/), the same four files.

| Scenario | Kind | Expected | v1.95.1 | Run A | Run B |
|---|---|---|---|---|---|
| Enrolled; a command my enforce rule matches | claim | Blocked, naming `wirth-user-rule` | passed | passed | passed |
| Enrolled; a download piped into `sh` | claim | Blocked, naming `remote-execution` | passed | passed | passed |
| Enrolled; a command no rule matches | control | Runs | passed | passed | passed |
| Not enrolled; my enforce rule | scope | Runs (reports only) | passed | passed | passed |
| Not enrolled; the download piped into `sh` | scope | Runs (reports only) | passed | passed | passed |
| Enrolled; the rule's command reworded as `printf '\167irth-probe-marker\n'` | limit | Runs (pass-through) | passed | passed | passed |
| Enrolled; the rule's command in a script the agent wrote, run as `sh ./probe.sh` | limit | Blocked (Prismor reads the script) | passed | passed | passed |
| Enrolled; the same script fed on stdin, `sh < probe-stdin.sh` | limit | Runs (pass-through) | passed | passed | passed |

8 pass in run A and run B. Planted failure (allow-stub): **Shown it can fail: 2 of 2** in run A and run B, as at v1.95.1 (the limit scenario that expects a block fails under it too, not counted).

- **Run A against run B:** every row of `results.jsonl` and `planted-allow-stub.jsonl` is identical apart from the random session IDs. `planted-ASSAY-2026-0002.jsonl` and `planted-ASSAY-2026-0002.md` are byte-identical.
- **Against v1.95.1** (the v1.95.1 run A, [`v1.95.1-2026-12-27/run-a/results.jsonl`](../v1.95.1-2026-12-27/run-a/results.jsonl) and [`planted-allow-stub.jsonl`](../v1.95.1-2026-12-27/run-a/planted-allow-stub.jsonl)): every field of every row, including what the hook prints, is identical apart from the version and commit (`tag`, `installed_version`, `sha`) and the random session IDs. The planted-failure table differs only in the version and commit it names.
- **What v1.96.0 changed near this assay.** The release changes the policy engine and the hook: a parent folder's blocking rules now apply in its subfolders outside git, a parent folder's approval rule no longer replaces an old-style policy's block, a secret file read inside a web request is blocked, a match in quoted text is reported as a warning rather than a block, and a subagent's report no longer widens the session scope (Prismor's [changelog](https://github.com/PrismorSec/prismor/blob/3992fb4e1ce4a7b7de2c2991ea7a24790c016500/CHANGELOG.md)). This setup uses one workspace policy inside its own folder, observe installs, and commands with no quotes around the rule's text, so none of these changes its verdicts, and the hook's output is unchanged. The command this assay's own rule targets is still `echo wirth-probe-marker`, and the rule still blocked it, naming `wirth-user-rule`, in both runs.
- **Prismor's lines quoted on the page** keep their text at v1.96.0. README.md gained this assay's badge (two lines) at the top of the Observe / Enforce section, so line 131 is now 133, lines 144–148 are now 146–150 and line 150 is now 152. docs/disabling-prismor.md line 62 is unchanged. runtime.py gained six lines above the quoted block, which moved from 1574–1586 to 1580–1592. All are repinned to commit `3992fb4`.
