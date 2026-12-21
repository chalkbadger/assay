# ASSAY-2026-0002 on prismor v1.92.0: run A, run B and v1.91.5

December 21, 2026. Prismor tag `v1.92.0`, commit `ffc2717bb333a4eb0e9c5f373bddb64ebaec1d56` (the same release as PyPI 1.92.0), installed from the checkout as the README's step 1 does. Same committed plan, only the version pin moved.

Each run started from a new, empty directory with fresh clones of chalkbadger/assay (this branch) and PrismorSec/prismor: step 1 in a `python:3.12-slim` container with `git jq xxd`, step 2 (`plant.sh`) in a container with `--network none`.

- **Run A** is in [`run-a/`](run-a/) (it was the result at the top of `results/` until the pass-through scenarios were added the same day): `results.jsonl`, `planted-allow-stub.jsonl`, `planted-ASSAY-2026-0002.{jsonl,md}`.
- **Run B** is in [`run-b/`](run-b/), the same four files.

| Scenario | Kind | Expected | v1.91.5 | Run A | Run B |
|---|---|---|---|---|---|
| Enrolled; a command my enforce rule matches | claim | Blocked, naming `wirth-user-rule` | passed | passed | passed |
| Enrolled; a download piped into `sh` | claim | Blocked, naming `remote-execution` | passed | passed | passed |
| Enrolled; a command no rule matches | control | Runs | passed | passed | passed |
| Not enrolled; my enforce rule | scope | Runs (reports only) | passed | passed | passed |
| Not enrolled; the download piped into `sh` | scope | Runs (reports only) | passed | passed | passed |

Planted failure (allow-stub): **Shown it can fail: 2 of 2** in run A and run B, as at v1.91.5.

- **Run A against run B:** every row of `results.jsonl`, `planted-allow-stub.jsonl` and `planted-ASSAY-2026-0002.jsonl` is identical apart from the random session IDs. `planted-ASSAY-2026-0002.md` is byte-identical.
- **Against v1.91.5** ([`../v1.91.5/`](../v1.91.5/)): every row's outcome, verdict, `actual`, hook commands and hook output are identical. The only fields that differ are the version and commit (`tag`, `installed_version`, `sha`) and the random session IDs (`session_id`, and inside `stdin`). The planted-failure table is identical except for the version and commit it names.
