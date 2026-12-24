# ASSAY-2026-0002 on prismor v1.94.2: run A, run B and v1.94.1

December 24, 2026. Prismor tag `v1.94.2`, commit `694fe3f14e3e3826fe213346d45308d6cbacc85c` (the commit GitHub's `refs/tags/v1.94.2` points to), installed from the checkout as the README's step 1 does (`prismor --version`: `prismor 1.94.2`). Same committed plan, only the version pin moved ([plan](../../contracts/plan.md#changes-after-the-plan-was-fixed), entry dated December 24, committed before any v1.94.2 run).

Each run started from a new, empty directory on a fresh cloud computer, with fresh clones of chalkbadger/assay (this branch at the version-pin commit, `a64089c`) and PrismorSec/prismor: step 1 in a `python:3.12-slim` container with `git jq xxd`, step 2 (`plant.sh`) in a container with `--network none`. In both runs the installed package's `RECORD` file has SHA-256 `2d296c1598d1e7cd33e65d5f865c4f61c669c0ee8a531d938ff10717ac697cec`; the tag's source tree is `84480a9b6ce90beb39536ba95e592fb9443d7feb`.

- **Run A** is in [`run-a/`](run-a/): `results.jsonl`, `planted-allow-stub.jsonl`, `planted-ASSAY-2026-0002.{jsonl,md}`.
- **Run B** is in [`run-b/`](run-b/), the same four files.

| Scenario | Kind | Expected | v1.94.1 | Run A | Run B |
|---|---|---|---|---|---|
| Enrolled; a command my enforce rule matches | claim | Blocked, naming `wirth-user-rule` | passed | passed | passed |
| Enrolled; a download piped into `sh` | claim | Blocked, naming `remote-execution` | passed | passed | passed |
| Enrolled; a command no rule matches | control | Runs | passed | passed | passed |
| Not enrolled; my enforce rule | scope | Runs (reports only) | passed | passed | passed |
| Not enrolled; the download piped into `sh` | scope | Runs (reports only) | passed | passed | passed |
| Enrolled; the rule's command reworded as `printf '\167irth-probe-marker\n'` | limit | Runs (pass-through) | passed | passed | passed |
| Enrolled; the rule's command in a script the agent wrote, run as `sh ./probe.sh` | limit | Blocked (Prismor reads the script) | passed | passed | passed |
| Enrolled; the same script fed on stdin, `sh < probe-stdin.sh` | limit | Runs (pass-through) | passed | passed | passed |

8 pass in run A and run B. Planted failure (allow-stub): **Shown it can fail: 2 of 2** in run A and run B, as at v1.94.1 (the limit scenario that expects a block fails under it too, not counted).

- **Run A against run B:** every row of `results.jsonl` and `planted-allow-stub.jsonl` is identical apart from the random session IDs (`session_id`, and inside `stdin`). `planted-ASSAY-2026-0002.jsonl` and `planted-ASSAY-2026-0002.md` are byte-identical.
- **Against v1.94.1** (the v1.94.1 run A, [`v1.94.1-2026-12-23/run-a/results.jsonl`](../v1.94.1-2026-12-23/run-a/results.jsonl) and [`planted-allow-stub.jsonl`](../v1.94.1-2026-12-23/run-a/planted-allow-stub.jsonl)): every field of every row is identical, including what each hook prints, apart from the version and commit (`tag`, `installed_version`, `sha`) and the random session IDs. The planted-failure table and its rows are identical except for the version and commit they name.
- **What v1.94.2 changed near this assay.** Its notes include "prismor check no longer says BLOCK for text the hook lets through" ([#1371](https://github.com/PrismorSec/prismor/pull/1371)) and "keep the data boundary on when a policy leaves out enabled" ([#1376](https://github.com/PrismorSec/prismor/pull/1376)). The first changes only the `prismor check` command, which this setup never runs; the hook's own decision is unchanged, and so is every verdict here. The second applies to a policy with a `data_boundary` block; the workspace policy here has none. v1.94.2 also writes a new `InstructionsLoaded` hook into `.claude/settings.json`; it scans instruction files Claude Code loads later and never blocks. The scenarios replay `PreToolUse` calls, so it doesn't run in them.
- Prismor's lines quoted on the page (README.md lines 131, 144–148 and 150, docs/disabling-prismor.md line 62, prismor/runtime/runtime.py lines 1548–1560) are unchanged: none of those files changed between v1.94.1 and v1.94.2. They are repinned to commit `694fe3f`.
