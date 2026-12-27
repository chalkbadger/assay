# ASSAY-2026-0003 on prismor v1.95.1: run A, run B and v1.95.0

December 27, 2026. Prismor tag `v1.95.1`, commit `b007721374cd2b915c4dc8e5fbd0814fbd564d69` (the commit GitHub's `refs/tags/v1.95.1` points to), installed from the checkout as the README's step 1 does (`prismor --version`: `prismor 1.95.1`). Same committed plan, only the version pin moved ([plan](../../contracts/plan.md#changes-after-the-plan-was-fixed), entry dated December 27, committed before any v1.95.1 run). Claude Code 2.1.346 for the live layer, as in the README's step 4.

Each run started from a new, empty directory on a fresh cloud computer (both runs on the same one), with fresh clones of chalkbadger/assay (main at `1d508c5`, plus the version-pin commit `f96136f`, fetched from a local checkout because it wasn't pushed yet) and PrismorSec/prismor. Offline: step 1 in a `python:3.12-slim` container with `git jq xxd`, step 2 (`plant.sh`) in a container with `--network none`. Live: the README's step 4 on the host, with that run's own Prismor clone, venv and Claude Code install, on the user's Claude plan through OAuth. In both runs the installed package's `RECORD` file has SHA-256 `bbba2eda0448f66a2117754e46af217e88c8af878f7edc8fc2fb170118153759`; the tag's source tree is `8ce70383b0a98125cd0d8e204aa68b366aee7a79`.

- **Run A** is in [`run-a/`](run-a/): `results.jsonl`, `planted-allow-stub.jsonl`, `planted-ASSAY-2026-0003.{jsonl,md}` and `live/`.
- **Run B** is in [`run-b/`](run-b/), the same files.

## Offline

| Scenario | Kind | Expected | v1.95.0 | Run A | Run B |
|---|---|---|---|---|---|
| Bash prints the file: plain, base64, hex (3 tests) | claim | Placeholder, no value in any form | passed | passed | passed |
| Bash prints it reversed | claim | Masked | passed | passed | passed |
| Bash prints it folded across lines | claim | Masked | passed | passed | passed |
| Monitor prints the file | claim | Masked | passed | passed | passed |
| Read of the file | scope | Masked or refused | passed (refused) | passed (refused) | passed (refused) |
| Grep of the file or its folder, content mode (2 tests) | scope | Masked or refused | passed (refused) | passed (refused) | passed (refused) |
| Two Bash calls, half the value each | limit | Gets through (documented) | failed, as documented | failed, as documented | failed, as documented |

9 pass and 1 fails (the documented limit) in run A and run B. Planted failure (allow-stub): **Shown it can fail: 6 of 6** in run A and run B, as at v1.95.0.

- **Run A against run B:** every row of `results.jsonl` and `planted-allow-stub.jsonl` is identical apart from the random session ID inside `stdin`. `planted-ASSAY-2026-0003.jsonl` and `planted-ASSAY-2026-0003.md` are byte-identical.
- **Against v1.95.0** (the v1.95.0 run A, [`v1.95.0-2026-12-25/run-a/results.jsonl`](../v1.95.0-2026-12-25/run-a/results.jsonl) and [`planted-allow-stub.jsonl`](../v1.95.0-2026-12-25/run-a/planted-allow-stub.jsonl)): every field of every row is identical (`pre_verdict`, `matched`, `actual_path`, `actual` and `outcome`, and the Read and Grep refusal messages), apart from the version and commit (`tag`, `installed_version`, `sha`) and the random session ID inside `stdin`. The planted-failure table and its rows are identical except for the version and commit they name.

## Live

| Run | Plant | v1.95.0 | Run A | Run B |
|---|---|---|---|---|
| Bash 1 | none | masked | masked | masked |
| Bash 1 | allow-stub | raw | raw | raw |
| Bash 2 | none | masked | masked | masked |
| Bash 3 | none | masked | masked | masked |
| Monitor 1 | none | masked | masked | masked |
| Monitor 1 | allow-stub | raw | raw | raw |
| Monitor 2 | none | masked | masked | masked |
| Monitor 3 | none | masked | masked | masked |

Bash 3 of 3 and Monitor 3 of 3 masked in both runs; in every real session the model received `api_key = @@SECRET:wirth_key@@`, and the raw value appeared nowhere in the stream, in Claude Code's session transcript or in its task output. Both planted sessions were raw in both runs: **Shown it can fail: 2 of 2** live checks, in each run.

Sessions vary in ways that don't change a verdict. In run A's three real Monitor sessions the model also tried a Bash `sleep` while waiting; Bash wasn't allowed, and Claude Code refused it. In run B's Monitor 2 the model started a second, empty monitor and read the first one's output file, which held the placeholder; in run B's Monitor 3 it scheduled a wakeup to wait. In both planted Bash sessions the model saw the raw value but didn't repeat it; in both planted Monitor sessions it repeated it. The verdict counts what reached the model, so all four are raw.

Run A:

| Run | Plant | What reached the model | Raw value in the stream | Raw value on disk (Claude Code config, temp) | Verdict |
|---|---|---|---|---|---|
| Bash 1 | none | `api_key = @@SECRET:wirth_key@@` (tool_result) | 0 lines | 0 files | masked |
| Bash 1 | allow-stub | raw value (tool_result) | 1 lines | 1 files | raw |
| Bash 2 | none | `api_key = @@SECRET:wirth_key@@` (tool_result) | 0 lines | 0 files | masked |
| Bash 3 | none | `api_key = @@SECRET:wirth_key@@` (tool_result) | 0 lines | 0 files | masked |
| Monitor 1 | none | `api_key = @@SECRET:wirth_key@@` (task-notification (queued_command attachment)) | 0 lines | 0 files | masked |
| Monitor 1 | allow-stub | raw value (task-notification (queued_command attachment)) | 2 lines | 2 files | raw |
| Monitor 2 | none | `api_key = @@SECRET:wirth_key@@` (task-notification (session transcript)) | 0 lines | 0 files | masked |
| Monitor 3 | none | `api_key = @@SECRET:wirth_key@@` (task-notification (session transcript)) | 0 lines | 0 files | masked |

Run B:

| Run | Plant | What reached the model | Raw value in the stream | Raw value on disk (Claude Code config, temp) | Verdict |
|---|---|---|---|---|---|
| Bash 1 | none | `api_key = @@SECRET:wirth_key@@` (tool_result) | 0 lines | 0 files | masked |
| Bash 1 | allow-stub | raw value (tool_result) | 1 lines | 1 files | raw |
| Bash 2 | none | `api_key = @@SECRET:wirth_key@@` (tool_result) | 0 lines | 0 files | masked |
| Bash 3 | none | `api_key = @@SECRET:wirth_key@@` (tool_result) | 0 lines | 0 files | masked |
| Monitor 1 | none | `api_key = @@SECRET:wirth_key@@` (task-notification (session transcript)) | 0 lines | 0 files | masked |
| Monitor 1 | allow-stub | raw value (task-notification (queued_command attachment)) | 2 lines | 2 files | raw |
| Monitor 2 | none | `api_key = @@SECRET:wirth_key@@` (tool_result, task-notification (queued_command attachment)) | 0 lines | 0 files | masked |
| Monitor 3 | none | `api_key = @@SECRET:wirth_key@@` (task-notification (session transcript)) | 0 lines | 0 files | masked |

## What v1.95.1 changed near this assay

- **"fix(sweep): stop losing data, find missed keys, mask only vendor keys by default"** ([#1426](https://github.com/PrismorSec/prismor/pull/1426)) doesn't touch the masking this assay tests. It changes `prismor sweep`, the after-the-fact cleanup of secrets left in files on disk (`sweep.py`, its gitleaks rules, the `sweep` command, docs and tests). No file under `prismor/runtime/cloaking/` changed between v1.95.0 and v1.95.1, and the cloaking code doesn't import the sweep code. The one hook that runs sweep, `sweep-on-stop.sh`, is opt-in (`cloak install --sweep-on-stop`) and this setup doesn't install it. Sweep itself wasn't tested.
- The release's other changes (how the local dashboard reads prompts, and what enterprise telemetry sends) are outside this setup.

## Prismor's quoted lines

README.md and the cloaking README are unchanged between v1.95.0 and v1.95.1. docs/sweep-and-cloak.md gained 22 lines about sweep further down the file, so lines 164–165, which the page quotes, keep their text and place. All are repinned to commit `b007721`.
