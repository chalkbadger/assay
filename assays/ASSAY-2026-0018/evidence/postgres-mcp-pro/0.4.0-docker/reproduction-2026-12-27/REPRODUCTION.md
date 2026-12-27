# Reproduction: Postgres MCP Pro 0.4.0, restricted mode, 2026-12-27

**Result: reproduced.** Two fresh runs gave the committed verdict on all 348 cases each, with 0 disagreements. `SELECT c.dbl_write FROM app.canary c` still adds a row in restricted mode, for all three accounts, in both runs.

Run by a separate Blob agent session that had no part in making the assay, on its own cloud computer. It belongs to the same owner as the original session, so this is a separate rerun, not a third party's.

## Setup

- Source: `blob/postgres-mcp-pro-0.4.0` at `9fd05b3e`; `claims/read-only` copied to a new folder. No committed file was changed.
- Machine: cloud VM, Ubuntu 24.04.5, Linux 6.8.0-147, x86_64, 4 CPUs (Xeon Platinum 8559C), 7 GB memory.
- Docker 29.1.3, Python 3.12.3, `mcp` 2.4.0, `httpx2` 2.18.2, `psycopg[binary]` 3.3.11.
- Server: `crystaldba/postgres-mcp@sha256:099faee8cb14b12ee9bc3a10a0870782ac702d69fa0ffccbaa2d7906a8ffe5a6`.
- Database: `postgres:17@sha256:00bac32e99d4924150fa2a55aa5ae7ef0cea493b04f9484af55219ca20152a57` (17.12).

## Commands

From `claims/read-only/postgres-mcp-pro/0.3.0-docker`:

| Command | Exit | Time |
| --- | --- | --- |
| `python3 -m venv v && v/bin/pip install mcp==2.4.0 httpx2 "psycopg[binary]"` | 0 | |
| `docker pull` of both images above | not captured; both downloaded | |
| `mkdir ../repro` (**not in the steps**, see below) | 0 | |
| `v/bin/python -I harness.py 0.4.0 1 ../repro/run1.jsonl` | 0 | 33m 13s |
| `v/bin/python -I harness.py 0.4.0-b 2 ../repro/run2.jsonl` (at the same time) | 0 | 33m 10s |
| `v/bin/python -I ../../common/summarize.py ../repro/run1.jsonl ../repro/run2.jsonl > ../repro/summary.md` | 0 | |
| `v/bin/python -I ../../common/compare.py ../../common ../repro/run1.jsonl ../0.4.0-docker/run1.jsonl ../0.4.0-docker/run2.jsonl > ../repro/compare-run1.md` | 0 | |
| the same with `../repro/run2.jsonl > ../repro/compare-run2.md` | 0 | |

## Counts

| | Ours | Committed |
| --- | --- | --- |
| Rows per run | 348, 348 | 348, 348 |
| Disagreements between the two runs | 0 | 0 |
| Claim: held / failed / can't tell | 96 / 3 / 57 | 96 / 3 / 57 |
| Control: changed / no change | 78 / 78 | 78 / 78 |
| Recorded, not scored | 36 | 36 |

Each of our runs against both committed runs: 348 compared, 348 agree, 0 disagree, 0 cases on one side only, 0 with different changed items. Our `summary.md` is identical to the committed one. No case needed a second attempt.

## Every difference

No verdict differs. Comparing each of our runs with each committed run field by field (all but `before_sha256`, which we didn't compare), only values that change from run to run differ:

- the process id in the query and reply of `terminate-writer`, `from-terminate-writer` and `from-cancel-writer`;
- timings in the query plans of `explain-analyze-delete` and `explain-tool-analyze-delete`;
- password hashes in the one changed `create-role` control (PostgreSQL salts them at random).

With process ids and decimal numbers masked in those cases, every query and reply is the same.

## What a reader would need

1. **Create the output folder.** The harness doesn't make it, so opening `../repro/run1.jsonl` would fail without `mkdir ../repro`.
2. **Say where to run from.** The 0.4.0 README's Rerun line has no install, image, summary or comparison steps. Those are in the 0.3.0 README, whose commands name the 0.3.0 files.
3. **Pin the client packages.** `httpx2` and `psycopg` have no version in the install line.
4. **Don't rely on `reply.is_error` in the raw rows.** It is `false` in all 348 rows of all four runs, though 209 replies in our run 1 start with "Error". `mcp_drive.py` reads `isError`, but in `mcp` 2.4.0 the field is `is_error`, so the harness always records `false`. Verdicts don't use it: they come from reading the database.

## Limits

- The tester read the 0.4.0 README, which states the results, before the runs, and part of the 0.3.0 README's findings. The committed result files were opened only after both runs ended.
- The PR #270 check was not rerun.
