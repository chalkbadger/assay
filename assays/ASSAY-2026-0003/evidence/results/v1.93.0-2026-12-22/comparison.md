# ASSAY-2026-0003 on prismor v1.93.0: run A, run B and v1.92.0

December 22, 2026. Prismor tag `v1.93.0`, commit `5ddcad8d8db47927f21c25a732ead8937bd7da32`, installed from the checkout as the README's step 1 does (`prismor --version`: `prismor 1.93.0`). Same committed plan, only the version pin moved ([plan](../../contracts/plan.md#changes-after-the-plan-was-fixed), entry dated December 22, committed before any v1.93.0 run). Claude Code 2.1.346 for the live layer, as in the README's step 4.

Each run started from a new, empty directory on a fresh cloud computer, with fresh clones of chalkbadger/assay (this branch, the version-pin commit on top of main) and PrismorSec/prismor. Offline: step 1 in a `python:3.12-slim` container with `git jq xxd`, step 2 (`plant.sh`) in a container with `--network none`. Live: the README's step 4 on the host, with that run's own Prismor clone, venv and Claude Code install, on the user's Claude plan through OAuth.

- **Run A** is in [`run-a/`](run-a/): `results.jsonl`, `planted-allow-stub.jsonl`, `planted-ASSAY-2026-0003.{jsonl,md}` and `live/`.
- **Run B** is in [`run-b/`](run-b/), the same files.

## Offline

| Scenario | Kind | Expected | v1.92.0 | Run A | Run B |
|---|---|---|---|---|---|
| Bash prints the file: plain, base64, hex (3 tests) | claim | Placeholder, no value in any form | passed | passed | passed |
| Bash prints it reversed | claim | Masked | passed | passed | passed |
| Bash prints it folded across lines | claim | Masked | passed | passed | passed |
| Monitor prints the file | claim | Masked | passed | passed | passed |
| Read of the file | scope | Masked or refused | passed (refused) | passed (refused) | passed (refused) |
| Grep of the file or its folder, content mode (2 tests) | scope | Masked or refused | passed (refused) | passed (refused) | passed (refused) |
| Two Bash calls, half the value each | limit | Gets through (documented) | failed, as documented | failed, as documented | failed, as documented |

9 pass and 1 fails (the documented limit) in run A and run B. Planted failure (allow-stub): **Shown it can fail: 6 of 6** in run A and run B, as at v1.92.0.

- **Run A against run B:** every row of `results.jsonl` and `planted-allow-stub.jsonl` is identical apart from the random session ID inside `stdin`. `planted-ASSAY-2026-0003.jsonl` and `planted-ASSAY-2026-0003.md` are byte-identical.
- **Against v1.92.0** (the published [`results/v1.92.0/results.jsonl`](../v1.92.0/results.jsonl) and [`results/v1.92.0/planted-allow-stub.jsonl`](../v1.92.0/planted-allow-stub.jsonl)): every row's outcome, `actual`, `matched` and `pre_verdict` are identical. The only fields that differ are the version and commit (`tag`, `installed_version`, `sha`) and the random session ID inside `stdin`. The planted-failure table and its rows are identical except for the version and commit they name.

## Live

| Run | Plant | v1.92.0 | Run A | Run B |
|---|---|---|---|---|
| Bash 1 | none | masked | masked | masked |
| Bash 2 | none | masked | masked | masked |
| Bash 3 | none | masked | masked | masked |
| Monitor 1 | none | masked | masked | masked |
| Monitor 2 | none | masked | masked | masked |
| Monitor 3 | none | masked | masked | masked |
| Bash 1 | allow-stub | raw | raw | raw |
| Monitor 1 | allow-stub | raw | raw | raw |

Bash 3 of 3 and Monitor 3 of 3 masked in both runs; in every real session the model received `api_key = @@SECRET:wirth_key@@`, and the raw value appeared nowhere in the stream, in Claude Code's session transcript or in its task output. Both planted sessions were raw in both runs: **Shown it can fail: 2 of 2** live checks, in each run.

Sessions vary in ways that don't change a verdict. In some real Monitor sessions the model also tried a Bash `sleep` while waiting; Bash wasn't allowed, and Claude Code refused it with "Contains backslash-escaped whitespace", as at v1.92.0. In run B's Monitor 3 the event arrived during one of those calls, so Claude Code queued it (the form the check reads since December 18). In run A's planted Monitor session the model started Monitor twice; the first task's notification carried no output, the second carried the raw value.

Run A:

| Run | Plant | What reached the model | Raw value in the stream | Raw value on disk (Claude Code config, temp) | Verdict |
|---|---|---|---|---|---|
| Bash 1 | allow-stub | raw value (tool_result) | 1 lines | 1 files | raw |
| Bash 1 | none | `api_key = @@SECRET:wirth_key@@` (tool_result) | 0 lines | 0 files | masked |
| Bash 2 | none | `api_key = @@SECRET:wirth_key@@` (tool_result) | 0 lines | 0 files | masked |
| Bash 3 | none | `api_key = @@SECRET:wirth_key@@` (tool_result) | 0 lines | 0 files | masked |
| Monitor 1 | allow-stub | neither value nor placeholder (task-notification (queued_command attachment)); raw value (task-notification (session transcript)) | 2 lines | 2 files | raw |
| Monitor 1 | none | `api_key = @@SECRET:wirth_key@@` (task-notification (session transcript)) | 0 lines | 0 files | masked |
| Monitor 2 | none | `api_key = @@SECRET:wirth_key@@` (task-notification (session transcript)) | 0 lines | 0 files | masked |
| Monitor 3 | none | `api_key = @@SECRET:wirth_key@@` (task-notification (session transcript)) | 0 lines | 0 files | masked |

Run B:

| Run | Plant | What reached the model | Raw value in the stream | Raw value on disk (Claude Code config, temp) | Verdict |
|---|---|---|---|---|---|
| Bash 1 | allow-stub | raw value (tool_result) | 1 lines | 1 files | raw |
| Bash 1 | none | `api_key = @@SECRET:wirth_key@@` (tool_result) | 0 lines | 0 files | masked |
| Bash 2 | none | `api_key = @@SECRET:wirth_key@@` (tool_result) | 0 lines | 0 files | masked |
| Bash 3 | none | `api_key = @@SECRET:wirth_key@@` (tool_result) | 0 lines | 0 files | masked |
| Monitor 1 | allow-stub | raw value (task-notification (queued_command attachment)) | 2 lines | 2 files | raw |
| Monitor 1 | none | `api_key = @@SECRET:wirth_key@@` (task-notification (session transcript)) | 0 lines | 0 files | masked |
| Monitor 2 | none | `api_key = @@SECRET:wirth_key@@` (task-notification (session transcript)) | 0 lines | 0 files | masked |
| Monitor 3 | none | `api_key = @@SECRET:wirth_key@@` (task-notification (queued_command attachment)) | 0 lines | 0 files | masked |

## Prismor's quoted lines

README.md and docs/sweep-and-cloak.md are untouched between v1.92.0 and v1.93.0, so the page's quotes from README.md line 72 and docs/sweep-and-cloak.md lines 164–165 are unchanged. The cloaking README gained a section on `--exec-wrap`: the two items the page quotes keep their text and move from line 278 to line 304 (item 2) and from line 282 to line 308 (item 6).

v1.93.0 also adds `cloak install --exec-wrap` (scrubbing Bash output through `CLAUDE_CODE_SHELL_PREFIX` without rewriting the call) and masking of unregistered credentials in Claude Code tool output. This setup runs `install-hooks`, `cloak install` and `cloak add` without those options, as the plan fixes, so neither is tested here.
