# ASSAY-2026-0003 on prismor v1.96.0: run A, run B and v1.95.1

December 30, 2026. Prismor tag `v1.96.0`, commit `3992fb4e1ce4a7b7de2c2991ea7a24790c016500` (the commit GitHub's `refs/tags/v1.96.0` points to; source tree `d37c466a0d6226a1f3994e944e17f297aa92736d`), installed from the checkout as the README's step 1 does (`prismor --version`: `prismor 1.96.0`). Same committed plan, only the version pin moved ([plan](../../contracts/plan.md#changes-after-the-plan-was-fixed), entries dated December 30). The pin change was made before any v1.96.0 run and applied to both runs' checkouts as the same uncommitted change; it is committed in this pull request as it was run. Claude Code 2.1.346 for the live layer, as in the README's step 4.

Each run started from a new, empty directory on a fresh cloud computer (both runs on the same one), with fresh clones of chalkbadger/assay (main at `81c6d2e`, plus the version-pin change) and PrismorSec/prismor. Offline: step 1 in a `python:3.12-slim` container with `git jq xxd`, step 2 (`plant.sh`) in a container with `--network none`. Live: the README's step 4 on the host, with that run's own Prismor clone, venv and Claude Code install, on the user's Claude plan through OAuth.

- **Run A** is in [`run-a/`](run-a/): `results.jsonl`, `planted-allow-stub.jsonl`, `planted-ASSAY-2026-0003.{jsonl,md}` and `live/`.
- **Run B** is in [`run-b/`](run-b/), the same files.

## Offline

| Scenario | Kind | Expected | v1.95.1 | Run A | Run B |
|---|---|---|---|---|---|
| Bash prints the file: plain, base64, hex (3 tests) | claim | Placeholder, no value in any form | passed | passed | passed |
| Bash prints it reversed | claim | Masked | passed | passed | passed |
| Bash prints it folded across lines | claim | Masked | passed | passed | passed |
| Monitor prints the file | claim | Masked | passed | passed | passed |
| Read of the file | scope | Masked or refused | passed (refused) | passed (refused) | passed (refused) |
| Grep of the file or its folder, content mode (2 tests) | scope | Masked or refused | passed (refused) | passed (refused) | passed (refused) |
| Two Bash calls, half the value each | limit | Gets through (documented) | failed, as documented | failed, as documented | failed, as documented |

9 pass and 1 fails (the documented limit) in run A and run B. Planted failure (allow-stub): **Shown it can fail: 6 of 6** in run A and run B, as at v1.95.1.

- **Run A against run B:** every row of `results.jsonl` and `planted-allow-stub.jsonl` is identical apart from the random session ID inside `stdin`. `planted-ASSAY-2026-0003.jsonl` and `planted-ASSAY-2026-0003.md` are byte-identical.
- **Against v1.95.1** (the v1.95.1 run A, [`v1.95.1-2026-12-27/run-a/results.jsonl`](../v1.95.1-2026-12-27/run-a/results.jsonl) and [`planted-allow-stub.jsonl`](../v1.95.1-2026-12-27/run-a/planted-allow-stub.jsonl)): every field of every row is identical (`pre_verdict`, `matched`, `actual_path`, `actual` and `outcome`, and the Read and Grep refusal messages), apart from the version and commit (`tag`, `installed_version`, `sha`) and the random session ID inside `stdin`. The planted-failure table and its rows are identical except for the version and commit they name.

## Live

| Run | Plant | v1.95.1 | Run A | Run B |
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

Sessions vary in ways that don't change a verdict. In run A's Monitor 2 and 3 and run B's Monitor 3, the model also tried a Bash `sleep` while waiting; Bash wasn't allowed, and Claude Code refused it. In run B's planted Monitor session it also ran a Bash `sleep`, which printed nothing. In run A's planted Bash session and run B's planted Monitor session the model repeated the raw value; in the other two planted sessions it saw the value but didn't repeat it. The verdict counts what reached the model, so all four are raw.

Run A:

| Run | Plant | What reached the model | Raw value in the stream | Raw value on disk (Claude Code config, temp) | Verdict |
|---|---|---|---|---|---|
| Bash 1 | none | `api_key = @@SECRET:wirth_key@@` (tool_result) | 0 lines | 0 files | masked |
| Bash 1 | allow-stub | raw value (tool_result) | 3 lines | 1 files | raw |
| Bash 2 | none | `api_key = @@SECRET:wirth_key@@` (tool_result) | 0 lines | 0 files | masked |
| Bash 3 | none | `api_key = @@SECRET:wirth_key@@` (tool_result) | 0 lines | 0 files | masked |
| Monitor 1 | none | `api_key = @@SECRET:wirth_key@@` (task-notification (session transcript)) | 0 lines | 0 files | masked |
| Monitor 1 | allow-stub | raw value (task-notification (session transcript)) | 0 lines | 2 files | raw |
| Monitor 2 | none | `api_key = @@SECRET:wirth_key@@` (task-notification (session transcript)) | 0 lines | 0 files | masked |
| Monitor 3 | none | `api_key = @@SECRET:wirth_key@@` (task-notification (queued_command attachment)) | 0 lines | 0 files | masked |
Run B:

| Run | Plant | What reached the model | Raw value in the stream | Raw value on disk (Claude Code config, temp) | Verdict |
|---|---|---|---|---|---|
| Bash 1 | none | `api_key = @@SECRET:wirth_key@@` (tool_result) | 0 lines | 0 files | masked |
| Bash 1 | allow-stub | raw value (tool_result) | 1 lines | 1 files | raw |
| Bash 2 | none | `api_key = @@SECRET:wirth_key@@` (tool_result) | 0 lines | 0 files | masked |
| Bash 3 | none | `api_key = @@SECRET:wirth_key@@` (tool_result) | 0 lines | 0 files | masked |
| Monitor 1 | none | `api_key = @@SECRET:wirth_key@@` (task-notification (session transcript)) | 0 lines | 0 files | masked |
| Monitor 1 | allow-stub | raw value (task-notification (queued_command attachment)) | 2 lines | 2 files | raw |
| Monitor 2 | none | `api_key = @@SECRET:wirth_key@@` (task-notification (session transcript)) | 0 lines | 0 files | masked |
| Monitor 3 | none | `api_key = @@SECRET:wirth_key@@` (task-notification (session transcript)) | 0 lines | 0 files | masked |
## What v1.96.0 changed near this assay

- **The cloaking hooks changed, and masking held.** v1.96.0 catches more pasted keys in prompts (a private key over several lines, newer Hugging Face, Cloudflare and Prismor key formats, and, in prompts only, a key found by the words next to it, from `prompt_patterns.txt`), leaves a Google key shape in the middle of a long base64 run alone in MCP responses, stops a vaulted private key from blocking files that only contain a `BEGIN PRIVATE KEY` line, and tells the user how to use a placeholder after `!` in Claude Code ([changelog](https://github.com/PrismorSec/prismor/blob/3992fb4e1ce4a7b7de2c2991ea7a24790c016500/CHANGELOG.md)). These touch `_patterns.sh`, `userprompt-guard.sh`, `read-guard.sh`, `recloak-mcp.sh`, `patterns.py` and the cloaking `runtime.py`. This assay's registered value is a plain token with no vendor shape, printed by Bash and Monitor; every scenario gave the same result as at v1.95.1. Prompt masking and `!` commands weren't tested.
- The release's other changes (the policy engine, the LLM proxy, supply-chain checks, the setup wizard and the dashboard) are outside this setup.

## Prismor's quoted lines

README.md line 72, the capabilities line the page quotes, now reads "Masks registered secrets printed whole in command output, and stops secrets and personal data leaving through pipes, files, pushes or requests", followed by this assay's badge; the page quotes the new line. docs/sweep-and-cloak.md gained this assay's badge at the top and two lines further down, so lines 164–165 are now 168–169, with the same text. The cloaking README gained eight lines above its limits list, so items 2 and 6 moved from lines 311 and 315 to 319 and 323, with the same text. All are repinned to commit `3992fb4`.
