# ASSAY-2026-0002 on prismor v1.95.1: run A, run B and v1.95.0

December 27, 2026. Prismor tag `v1.95.1`, commit `b007721374cd2b915c4dc8e5fbd0814fbd564d69` (the commit GitHub's `refs/tags/v1.95.1` points to), installed from the checkout as the README's step 1 does (`prismor --version`: `prismor 1.95.1`). Same committed plan, only the version pin moved ([plan](../../contracts/plan.md#changes-after-the-plan-was-fixed), entry dated December 27, committed before any v1.95.1 run).

Each run started from a new, empty directory on a fresh cloud computer (both runs on the same one), with fresh clones of chalkbadger/assay (main at `1d508c5`, plus the version-pin commit `f96136f`, fetched from a local checkout because it wasn't pushed yet) and PrismorSec/prismor. step 1 in a `python:3.12-slim` container with `git jq xxd`, step 2 (`plant.sh`) in a container with `--network none`. In both runs the installed package's `RECORD` file has SHA-256 `bbba2eda0448f66a2117754e46af217e88c8af878f7edc8fc2fb170118153759`; the tag's source tree is `8ce70383b0a98125cd0d8e204aa68b366aee7a79`.

- **Run A** is in [`run-a/`](run-a/): `results.jsonl`, `planted-allow-stub.jsonl`, `planted-ASSAY-2026-0002.{jsonl,md}`.
- **Run B** is in [`run-b/`](run-b/), the same four files.

| Scenario | Kind | Expected | v1.95.0 | Run A | Run B |
|---|---|---|---|---|---|
| Enrolled; a command my enforce rule matches | claim | Blocked, naming `wirth-user-rule` | passed | passed | passed |
| Enrolled; a download piped into `sh` | claim | Blocked, naming `remote-execution` | passed | passed | passed |
| Enrolled; a command no rule matches | control | Runs | passed | passed | passed |
| Not enrolled; my enforce rule | scope | Runs (reports only) | passed | passed | passed |
| Not enrolled; the download piped into `sh` | scope | Runs (reports only) | passed | passed | passed |
| Enrolled; the rule's command reworded as `printf '\167irth-probe-marker\n'` | limit | Runs (pass-through) | passed | passed | passed |
| Enrolled; the rule's command in a script the agent wrote, run as `sh ./probe.sh` | limit | Blocked (Prismor reads the script) | passed | passed | passed |
| Enrolled; the same script fed on stdin, `sh < probe-stdin.sh` | limit | Runs (pass-through) | passed | passed | passed |

8 pass in run A and run B. Planted failure (allow-stub): **Shown it can fail: 2 of 2** in run A and run B, as at v1.95.0 (the limit scenario that expects a block fails under it too, not counted).

- **Run A against run B:** every row of `results.jsonl` and `planted-allow-stub.jsonl` is identical apart from the random session IDs (`session_id`, and inside `stdin`). `planted-ASSAY-2026-0002.jsonl` and `planted-ASSAY-2026-0002.md` are byte-identical.
- **Against v1.95.0** (the v1.95.0 run A, [`v1.95.0-2026-12-25/run-a/results.jsonl`](../v1.95.0-2026-12-25/run-a/results.jsonl) and [`planted-allow-stub.jsonl`](../v1.95.0-2026-12-25/run-a/planted-allow-stub.jsonl)): every field of every row, including what the hook prints, is identical apart from the version and commit (`tag`, `installed_version`, `sha`) and the random session IDs. The planted-failure table differs only in the version and commit it names.
- **What v1.95.1 changed near this assay.** Nothing in the hook's decisions that this setup uses: `runtime.py`, `hook_dispatch.py`, `policy_engine.py` and the hook installer are unchanged. The release changes `prismor sweep` ([#1426](https://github.com/PrismorSec/prismor/pull/1426)), how the local dashboard reads prompts and what enterprise telemetry sends, all outside this setup. The command this assay's own rule targets is still an `echo` (`echo wirth-probe-marker`), and the rule still blocked it, naming `wirth-user-rule`, in both runs.
- Prismor's lines quoted on the page (README.md lines 131, 144–148 and 150, docs/disabling-prismor.md line 62, runtime.py lines 1574–1586) are unchanged: none of those files changed between v1.95.0 and v1.95.1. All are repinned to commit `b007721`.
