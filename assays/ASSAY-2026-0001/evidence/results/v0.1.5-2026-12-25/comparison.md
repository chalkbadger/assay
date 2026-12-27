# ASSAY-2026-0001 on Deadstop v0.1.5: run A, run B and v0.1.4

Deadstop v0.1.5, tag `v0.1.5`, commit [`573b553`](https://github.com/rahshaun44-byte/deadstop/tree/573b5530e95c764eb0b3bff7817c9d66de0a82df). Tests from chalkbadger/assay `8bff773`, with only the version pins moved to v0.1.5 ([plan entry](../../PLAN.md#rerun-on-v015-december-25-2026)).

Runs A and B ran one after the other on a new cloud computer, each from fresh clones in a new empty directory, offline in a separate network namespace with only loopback, as a regular user. Ubuntu 24.04, Python 3.12.3, pytest 9.2.0, 4 CPUs. Each run's `run.log` lists every command of the [rerun steps](../../README.md#rerun) with its exit status; `netcheck.txt` shows github.com unreachable and loopback working inside the namespace.

| | Run A | Run B | v0.1.4 (Dec 21) |
|---|---|---|---|
| `check_plant.sh`, `check_pipeline.py` | exit 0 | exit 0 | exit 0 |
| `run.sh` | 128 passed, exit 0 | 128 passed, exit 0 | 128 passed |
| `plant.sh` | exit 0 | exit 0 | exit 0 |
| passthrough plant | 115 failed | 115 failed | 115 failed |
| lenient-decode plant | 116 failed | 116 failed | 116 failed |
| allow-all plant | 59 failed | 59 failed | 59 failed |
| Shown it can fail | 105 of 105 | 105 of 105 | 105 of 105 |
| `verify_results.py` | exit 0 | exit 0 | exit 0 |
| `wirth validate` / `wirth check results.xml` | passed / 34 cited tests passed | passed / 34 cited tests passed | |
| Very long path refused in | 0.0 s | 0.0 s | 22.1 s, 22.6 s |

- **Outcomes.** All 128 scenarios have the same kind and outcome in run A, run B and v0.1.4, in the ordinary run and under each of the three plants ([`comparison-v0.1.4.tsv`](comparison-v0.1.4.tsv)): 105 claim cases held, 2 controls passed, 16 scope cases and 5 limits as planned.
- **Planted table.** `planted.jsonl` and `planted-summary.txt` are byte-identical in run A, run B and the v0.1.4 results.
- **What the server received.** In every scenario and mode, the bytes the server received and the tools it ran are the same in both runs and on v0.1.4.
- **Other field differences** ([`field-diffs.tsv`](field-diffs.tsv)):
  - the very long path's `reply_seconds`: under 0.1 s on v0.1.5 against about 22 s on v0.1.4, with the same refusal ("no rule matches (default deny)");
  - the same field in the three planted runs, where the call reaches the demo server and the time is the demo server's;
  - the random approval reference in the held `EDIT_ISSUE` reply;
  - under allow-all, where the stored reply of the journal-lock case is cut short, which moves with the length of the scratch folder's path. The full reply text is the same.
