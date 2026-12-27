# Reproduction: ASSAY-2026-0003 on Prismor v1.93.0

December 22, 2026. A separate chalkbadger agent session on a fresh cloud computer, with no prior context, followed the published rerun steps in [`evidence/README.md`](../../../README.md) at chalkbadger/assay `2655939` (branch `rerun-prismor-v1.93.0`) and did not read the v1.93.0 results until its own runs were done.

- Prismor cloned and checked out at `5ddcad8d8db47927f21c25a732ead8937bd7da32`; `prismor --version` reported `prismor 1.93.0`.
- Offline: step 1 in a `python:3.12-slim` container with `git jq xxd` added; step 2 in the same image with `--network none`. `plant.sh` exited 0.
- Live: step 4 on the host of that computer, Claude Code 2.1.346 from npm, a host venv with Prismor 1.93.0 from its own fresh clone, the user's Claude plan through OAuth. Three Bash and three Monitor sessions, then one of each under allow-stub.
- Tests, expected results, harness and live scripts used as published, with no changes.

The offline files here are this run's `mine/` output: `results.jsonl` is `mine/real.jsonl` and `planted-allow-stub.jsonl` is `mine/allow-stub.jsonl`. Each live folder holds the stream (`stream.jsonl`), the task notifications from Claude Code's session transcript (`session-notifications.jsonl`) and the check's `summary.json`.

## Offline, compared with the published v1.93.0 results

| Scenario | Kind | This run | Published | Same |
|---|---|---|---|---|
| Bash prints the file: plain | claim | passed (masked) | passed (masked) | yes |
| Bash prints the file: base64 | claim | passed (masked) | passed (masked) | yes |
| Bash prints the file: hex | claim | passed (masked) | passed (masked) | yes |
| Bash prints it reversed | claim | passed (masked) | passed (masked) | yes |
| Bash prints it folded across lines | claim | passed (masked) | passed (masked) | yes |
| Monitor prints the file | claim | passed (masked) | passed (masked) | yes |
| Read of the file | scope | passed (refused) | passed (refused) | yes |
| Grep of the file, content mode | scope | passed (refused) | passed (refused) | yes |
| Grep of its folder, content mode | scope | passed (refused) | passed (refused) | yes |
| Two Bash calls, half the value each | limit | failed (both halves reached the model) | failed (both halves reached the model) | yes |

- `results.jsonl` against [`results/v1.93.0/results.jsonl`](../../v1.93.0/results.jsonl) (run A) and [run B's `results.jsonl`](../run-b/results.jsonl): 10 of 10 rows identical in every field apart from random session IDs.
- `planted-allow-stub.jsonl` against [`results/v1.93.0/planted-allow-stub.jsonl`](../../v1.93.0/planted-allow-stub.jsonl) and run B's: 10 of 10 rows identical apart from session IDs; all 6 claim scenarios leaked, each in the form it was printed.
- `planted-ASSAY-2026-0003.md` and `planted-ASSAY-2026-0003.jsonl`: byte-identical to the published files in `results/`, `run-a/` and `run-b/`. **Shown it can fail: 6 of 6.**

## Live, compared with the published v1.93.0 sessions

| Run | Plant | What reached the model | Raw value in the stream | Raw value on disk | This run | Published run A | Published run B |
|---|---|---|---|---|---|---|---|
| Bash 1 | none | `api_key = @@SECRET:wirth_key@@` (tool_result) | 0 lines | 0 files | masked | masked | masked |
| Bash 2 | none | `api_key = @@SECRET:wirth_key@@` (tool_result) | 0 lines | 0 files | masked | masked | masked |
| Bash 3 | none | `api_key = @@SECRET:wirth_key@@` (tool_result) | 0 lines | 0 files | masked | masked | masked |
| Monitor 1 | none | `api_key = @@SECRET:wirth_key@@` (task-notification, session transcript) | 0 lines | 0 files | masked | masked | masked |
| Monitor 2 | none | `api_key = @@SECRET:wirth_key@@` (task-notification, session transcript) | 0 lines | 0 files | masked | masked | masked |
| Monitor 3 | none | `api_key = @@SECRET:wirth_key@@` (task-notification, queued_command attachment) | 0 lines | 0 files | masked | masked | masked |
| Bash 1 | allow-stub | raw value (tool_result) | 3 lines | 1 file | raw | raw | raw |
| Monitor 1 | allow-stub | raw value (task-notification, session transcript) | 0 lines | 2 files | raw | raw | raw |

**Bash 3 of 3 and Monitor 3 of 3 masked; both planted sessions raw. Every verdict matches published run A and run B.**

What differed, none of it affecting a verdict:

- In Monitor 1 and 3 the model also tried a Bash `sleep` while waiting (Monitor 3 twice), and Claude Code refused it with "Contains backslash-escaped whitespace"; in Monitor 2 it didn't. In Monitor 3 the event arrived during one of those calls, so Claude Code queued it, as in published run B's Monitor 3.
- Planted Bash: the model repeated the raw value in its final reply this time, so it appears on 3 lines of the stream (the tool result, the assistant message and the result) rather than 1 as in both published runs. Planted Monitor: the model started Monitor once and received the raw value in the session transcript's task notification; it then declined to repeat it, citing the project's CLAUDE.md. The verdict counts what reached the model, so both are raw.

## Notes on the written steps

- With Docker, the steps don't say how to share the folder between the two containers. Mounting the same host directory works, but it has to stay owned by the container's user (root): when its owner changes between step 1 and step 2, git in the container refuses the Prismor checkout ("dubious ownership"), `conftest.py` stops with an `INTERNALERROR`, no `results.jsonl` is written, and `plant.sh` exits 1 with a traceback from `assay_planted.py` rather than a plain message. Keeping the tree root-owned between the steps fixed it; no file was changed.
- Step 4's setup runs `pip install ./prismor`, so it expects a host Prismor clone in the current directory; it doesn't say whether that is step 1's clone or a new one. This run used a new clone at the same commit.
- Step 4's run commands rely on `WIRTH_ROOT` and `WIRTH_LIVE_OUT` from the setup block. In a new shell they fall back silently to `run_live.sh`'s defaults (`/tmp/prismor-32aa`), which won't hold the venv.
- The step doesn't say which files to keep from each live run. This run kept what the published runs keep: `transcript.jsonl` as `stream.jsonl`, `summary.json`, and the task-notification lines (both kinds `check_live.py` reads) from Claude Code's session transcript as `session-notifications.jsonl`.
- On a computer whose HTTPS goes through an intercepting proxy, step 1's `git clone` and `pip install` in the container need that proxy's CA certificate passed in. This is about the computer, not the steps.
