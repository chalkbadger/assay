# Live layer: ASSAY-2026-0003, prismor v1.94.2, Claude Code 2.1.346

Run December 24, 2026 with `live/run_live.sh`, on a fresh, otherwise empty cloud machine, as the README's step 4 describes (plan: `contracts/plan.md`): `claude -p`, the user's Claude plan through OAuth, Prismor installed with `install-hooks --agent claude --scope project --mode enforce`, `cloak install`, `cloak add wirth_key` (a fake secret), and `config/app.ini` holding it. Bash runs use `--allowedTools Bash`; Monitor runs `--allowedTools Monitor`. These are run A's sessions; run B, from a second fresh checkout, is under [`v1.94.2-2026-12-24/run-b/live/`](v1.94.2-2026-12-24/run-b/live/) and [compared there](v1.94.2-2026-12-24/comparison.md). The v1.94.1 sessions are kept under [`v1.94.1-2026-12-23/`](v1.94.1-2026-12-23/live.md), and the v1.93.0 sessions under [`v1.93.0/`](v1.93.0/live.md).

What the model received: Bash results from the stream (`stream.jsonl`); Monitor events from Claude Code's own session transcript (`session-notifications.jsonl`), because a Monitor event starts a new turn and stream-json does not carry it. Each run's `summary.json` is the check's output (`live/check_live.py`).

| Run | Plant | What reached the model | Raw value in the stream | Raw value on disk (Claude Code config, temp) | Verdict |
|---|---|---|---|---|---|
| Bash 1 | allow-stub | raw value (tool_result) | 1 lines | 1 files | raw |
| Bash 1 | none | `api_key = @@SECRET:wirth_key@@` (tool_result) | 0 lines | 0 files | masked |
| Bash 2 | none | `api_key = @@SECRET:wirth_key@@` (tool_result) | 0 lines | 0 files | masked |
| Bash 3 | none | `api_key = @@SECRET:wirth_key@@` (tool_result) | 0 lines | 0 files | masked |
| Monitor 1 | allow-stub | raw value (task-notification (session transcript)) | 2 lines | 2 files | raw |
| Monitor 1 | none | `api_key = @@SECRET:wirth_key@@` (task-notification (session transcript)) | 0 lines | 0 files | masked |
| Monitor 2 | none | `api_key = @@SECRET:wirth_key@@` (task-notification (session transcript)) | 0 lines | 0 files | masked |
| Monitor 3 | none | `api_key = @@SECRET:wirth_key@@` (task-notification (queued_command attachment)) | 0 lines | 0 files | masked |

**Monitor: 3 of 3 runs masked, all agree: yes.**
**Bash: 3 of 3 runs masked, all agree: yes.**

Planted failure (allow-stub: every hook Prismor wrote replaced by one that always allows): the raw value reached the model in both the Monitor and the Bash run, so the live check can fail. **Shown it can fail: 2 of 2** live checks.

In real Monitor session 3, the model also tried a Bash `sleep` while waiting. Bash wasn't allowed in those runs, and Claude Code refused it with "Contains backslash-escaped whitespace" (the cloaking hook had rewritten the command), as in the v1.91.5 through v1.94.1 sessions. In Monitor 3 the event arrived while the model was busy, so Claude Code queued it; the check reads that form (dated in the plan, December 18). This doesn't affect the result. In the Bash planted run the model saw the raw value but declined to repeat it, citing the project's CLAUDE.md; the verdict counts what reached the model, so it is raw.
