# ASSAY-2026-0009 rerun on Claude Code 2.1.355 (2026-12-22)

Claude Code 2.1.355 gives the same results as 2.1.353 on every row: 36 of 41 routes held, 5 not tested yet (U4, J4, L4, F1d, F4), none failed. Every plant made its scenarios fail, every control passed, and every route-is-real control and scope row came out as before. Two runs from fresh clones on two new computers agree with each other and with the published 2.1.353 results ([comparison.md](comparison.md)).

## What changed

Only the version pin, as [PLAN.md Change 8](../../PLAN.md#changes-after-the-plan-was-fixed) records:

> 8. **Rerun on Claude Code 2.1.355, 2026-12-22: the version pin moves.** The harness installs and checks 2.1.355 exactly as it installed and checked 2.1.353; nothing else in the plan, the harness or the tests changes, and no verdict rule changes.

- Tarball: `claude-code-linux-x64-2.1.355.tgz`, published to npm 2026-12-22T05:48Z
- Tarball SHA-256: `b117921a1b74f2c6a3f97325ec3ca185cdc0180ab8d83eeba8441947632f831f`. It matches npm's `dist.integrity` (`sha512-CSrXimA9…tjQ==`) and `dist.shasum` (`3353e33d5cf4525d8ebc54aa0e10d85674b5731d`).
- Binary `package/claude` SHA-256: `74c5538dddbdbacc701f55ada9b49f5b28790929678fcefe7e2e0c0331e48eb2`. It matches the `linux-x64` checksum in Anthropic's release manifest for 2.1.355 (commit `19164ba72eec79de40fc30ae8e6ecc23bb2584a9`).
- `claude --version`: `2.1.355 (Claude Code)`

## The two runs

Both runs started from a fresh clone of chalkbadger/assay main at `1bc0cf74b5dd8de1b515c8245c6ba601242fd5c0`, each on a new, disposable Ubuntu 24.04.5 x64 cloud computer. Neither had an Anthropic login or a token of any kind. Each run made the same pin move on its own and followed the evidence README's "Run it" steps: `setup.sh` with the new tarball (both hash checks passed), `sudo -n ./run.sh` (3 runs and the judge), `python3 -m pytest -q tests` (144 passed) and `python3 -I harness/judge.py`.

| | Run A | Run B |
| --- | --- | --- |
| Computer | c-87b5b87ca56f3bb44ebdccf3 | c-b76d0827d3f7ebb9f05421af (a separate session, from the written steps) |
| run.sh | 37 min; `assay.py` exit 1, `judge.py` exit 1 | 38 min; `assay.py` exit 1, `judge.py` exit 1 |
| pytest | 144 passed | 144 passed |
| Folder | [run-a/](run-a/) | [run-b/](run-b/) |

`run.sh` exits 1 on 2.1.355 for the same reasons as on 2.1.353: the 5 routes not tested yet, S3-none and S4-none can't tell, and S11 not tested yet. That is the published result, not a new failure.

The two pin moves differ in one line of documentation: run A also updated the binary path in the README's Files table, and run B didn't ([run-b/pin-move.diff](run-b/pin-move.diff)). The harness and test changes are identical.

In run B, the extra `judge.py` step after `run.sh` couldn't overwrite the verdict files, because `run.sh` runs as root and leaves them owned by root ([run-b/judge-rerun.txt](run-b/judge-rerun.txt)). The verdict files `run.sh` wrote are the ones in [run-b/](run-b/). Regenerating them here from run B's rows gave byte-identical files.

## Files

- `run-a/`, `run-b/`: `run-{1,2,3}.jsonl`, `verdicts.{json,md}`, `raw/` (per-scenario logs), the `run.sh` log, pytest output and `claude --version`. Run B also has its hashes, its pin-move diff and its own notes (`run-b-notes.md`).
- [comparison.md](comparison.md): 2.1.353 against both runs, row by row and verdict by verdict.
- `compare_rows.py`, `compare_verdicts.py`: the scripts that make it.
- `SHA256SUMS`: every file in this folder.
