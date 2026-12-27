# ASSAY-2026-0009 rerun on Claude Code 2.1.358 (2026-12-24)

Claude Code 2.1.358 gives the same results as 2.1.357 on every row: 36 of 41 routes held, 5 not tested yet (U4, J4, L4, F1d, F4), none failed. Every plant made its scenarios fail, every control passed, and every route-is-real control and scope row came out as before. Two runs from fresh clones agree with each other and with the 2.1.357 results ([comparison.md](comparison.md)).

## What changed

Only the version pin, as [PLAN.md Change 10](../../PLAN.md#changes-after-the-plan-was-fixed) records:

> 10. **Rerun on Claude Code 2.1.358, 2026-12-24: the version pin moves.** The harness installs and checks 2.1.358 exactly as it installed and checked 2.1.357; nothing else in the plan, the harness or the tests changes, and no verdict rule changes.

- Tarball: `claude-code-linux-x64-2.1.358.tgz`, published to npm 2026-12-24T03:50Z (`@anthropic-ai/claude-code@2.1.358` itself at 03:45Z; `latest`)
- Tarball SHA-256: `2da49c7c61ec87f27789f9f2e0cbd40b39a1dffa156f10df74c3e674cd83368a`. Computed from the downloaded tarball; the same file matches npm's `dist.integrity` (`sha512-hJzq7K+o…LfF1KA==`) and `dist.shasum` (`68f531e1fa0af6d40f676501056e296d09fb85f5`).
- Binary `package/claude` SHA-256: `b4867406bbf4053e627d466a46dde08b509962e4f0cd240deefc08ed440617d5`. It matches the `linux-x64` checksum in Anthropic's release manifest for 2.1.358 (`https://downloads.claude.ai/claude-code-releases/2.1.358/manifest.json`, commit `f6d7097ae9a8616c0119112997c410bb12a086dc`, built 2026-12-24T02:07:36Z).
- `claude --version`: `2.1.358 (Claude Code)`

## The two runs

Both runs started from their own fresh clone of chalkbadger/assay at `af5e6fc7c08ec6e0f0c39d8affd1d961828fd799` (branch `assay-0009-rerun-2.1.357`, the 2.1.357 rerun), each in its own new, empty folder, and applied the same pin move ([run-a/pin-move.diff](run-a/pin-move.diff), identical in run B). Both ran on one new, disposable Ubuntu 24.04.5 x64 cloud computer (c-9dbc59700721aedc59b69ac4), one after the other, with no Anthropic login and no token of any kind. Before each run, the installed binary (`/opt/assay`), the managed settings folder (`/etc/claude-code`), the marker folders and the test user `assay` with its home folder were removed, so `setup.sh` set each run up from nothing. Each followed the evidence README's "Run it" steps: `setup.sh` with a freshly downloaded tarball (both hash checks passed), `sudo -n ./run.sh` (3 runs and the judge), `python3 -m pytest -q tests` and `python3 -I harness/judge.py results`.

| | Run A | Run B |
| --- | --- | --- |
| Computer | c-9dbc59700721aedc59b69ac4 | the same computer, from a second fresh clone in a new folder, after run A, with run A's install and test user removed |
| run.sh | 45 min; `assay.py` exit 1, `judge.py` exit 1 | 45 min; `assay.py` exit 1, `judge.py` exit 1 |
| pytest | 144 passed | 144 passed |
| judge.py rerun | regenerated verdicts byte-identical | regenerated verdicts byte-identical |
| Folder | [run-a/](run-a/) | [run-b/](run-b/) |

`run.sh` exits 1 on 2.1.358 for the same reasons as on 2.1.353, 2.1.355 and 2.1.357: the 5 routes not tested yet, S3-none and S4-none can't tell, and S11 not tested yet. That is the published result, not a new failure.

As in the 2.1.357 rerun, run B used the same computer as run A rather than a second new one, and was not a separate session.

## Files

- `run-a/`, `run-b/`: `run-{1,2,3}.jsonl`, `verdicts.{json,md}`, `raw/` (per-scenario logs), the `run.sh` log, `setup.sh` log, pytest and `judge.py` output, `claude --version`, the tarball and binary hashes, the commit cloned, the pin-move diff and the elapsed time.
- [comparison.md](comparison.md): 2.1.357 against both runs, row by row and verdict by verdict.
- `compare_rows.py`, `compare_verdicts.py`: the scripts that make it (the 2.1.357 rerun's, with the version labels moved).
- `SHA256SUMS`: every file in this folder.
