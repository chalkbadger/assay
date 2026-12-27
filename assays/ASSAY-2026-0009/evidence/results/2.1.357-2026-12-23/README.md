# ASSAY-2026-0009 rerun on Claude Code 2.1.357 (2026-12-23)

Claude Code 2.1.357 gives the same results as 2.1.355 on every row: 36 of 41 routes held, 5 not tested yet (U4, J4, L4, F1d, F4), none failed. Every plant made its scenarios fail, every control passed, and every route-is-real control and scope row came out as before. Two runs from fresh clones agree with each other and with the published 2.1.355 results ([comparison.md](comparison.md)).

## What changed

Only the version pin, as [PLAN.md Change 9](../../PLAN.md#changes-after-the-plan-was-fixed) records:

> 9. **Rerun on Claude Code 2.1.357, 2026-12-23: the version pin moves.** The harness installs and checks 2.1.357 exactly as it installed and checked 2.1.355; nothing else in the plan, the harness or the tests changes, and no verdict rule changes.

- Tarball: `claude-code-linux-x64-2.1.357.tgz`, published to npm 2026-12-23T02:56Z (`@anthropic-ai/claude-code@2.1.357` itself at 02:55Z; `latest`)
- Tarball SHA-256: `d6171f94a00222373b9d7ee93b5c052f1d89776c0b549e55e286626a1c430c56`. Computed from the downloaded tarball; the same file matches npm's `dist.integrity` (`sha512-J15D4dJr…Ph9kwg==`) and `dist.shasum` (`61e95c63a95c54884ad9a6fd260425f16a81cd2a`).
- Binary `package/claude` SHA-256: `13a0a73b1ffac5dd027d6ae91715fe2d23f5c64d6a48ddf70b7012f9ece5dc62`. It matches the `linux-x64` checksum in Anthropic's release manifest for 2.1.357 (`https://downloads.claude.ai/claude-code-releases/2.1.357/manifest.json`, commit `86501ec885b46caf5007600d20226369d945b013`, built 2026-12-23T01:54:29Z).
- `claude --version`: `2.1.357 (Claude Code)`

## The two runs

Both runs started from their own fresh clone of chalkbadger/assay main at `bdf6225db6f275c590682a7ab99ee44aac5095d0` and applied the same pin move ([run-a/pin-move.diff](run-a/pin-move.diff), identical in run B). Both ran on one new, disposable Ubuntu 24.04.5 x64 cloud computer (c-60b1fbccf100994e44e83c1b), one after the other, with no Anthropic login and no token of any kind. Each followed the evidence README's "Run it" steps: `setup.sh` with the new tarball (both hash checks passed), `sudo -n ./run.sh` (3 runs and the judge), `python3 -m pytest -q tests` and `python3 -I harness/judge.py results`.

| | Run A | Run B |
| --- | --- | --- |
| Computer | c-60b1fbccf100994e44e83c1b | the same computer, from a second fresh clone, after run A |
| run.sh | 37 min; `assay.py` exit 1, `judge.py` exit 1 | 38 min; `assay.py` exit 1, `judge.py` exit 1 |
| pytest | 144 passed | 144 passed |
| judge.py rerun | regenerated verdicts byte-identical | regenerated verdicts byte-identical |
| Folder | [run-a/](run-a/) | [run-b/](run-b/) |

`run.sh` exits 1 on 2.1.357 for the same reasons as on 2.1.353 and 2.1.355: the 5 routes not tested yet, S3-none and S4-none can't tell, and S11 not tested yet. That is the published result, not a new failure.

Unlike the 2.1.355 rerun, run B used the same computer as run A rather than a second new one. Each run reinstalled from its own clone with `setup.sh`, and the harness gives every scenario a fresh home folder, project, outside file and marker folder.

## Files

- `run-a/`, `run-b/`: `run-{1,2,3}.jsonl`, `verdicts.{json,md}`, `raw/` (per-scenario logs), the `run.sh` log, `setup.sh` log, pytest and `judge.py` output, `claude --version`, the tarball and binary hashes, the commit cloned, the pin-move diff and the elapsed time.
- [comparison.md](comparison.md): 2.1.355 against both runs, row by row and verdict by verdict.
- `compare_rows.py`, `compare_verdicts.py`: the scripts that make it (the 2.1.355 rerun's, with the version labels moved).
- `SHA256SUMS`: every file in this folder.
