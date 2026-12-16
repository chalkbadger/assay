# ASSAY-2026-0007 · Composio session tool policy tests

[Assay](../../../index.md) · [Plan](../../PLAN.md) · [Rerun](../../README.md#rerun) · [Results](../../results/results-live-1.jsonl)

## What each file checks

- [test_denied.py](test_denied.py): a blocked tool called directly under all five policy shapes, over the REST API, in other spellings, after `session.update()`, and 20 at once beside 20 allowed calls.
- [test_batch.py](test_batch.py): batches mixing the allowed search and the blocked edit, in every order and spelling in the plan, and the same batch through the session's MCP address.
- [test_paths.py](test_paths.py): a direct `tools/call` on the session's MCP address, proxy calls to the filtered Custom MCP toolkit (can't tell: their control failed), and `run_composio_tool()` in Composio's sandbox.
- [test_proxy_builtin.py](test_proxy_builtin.py): proxy calls to the built-in Metabase toolkit through the meta tool, the sandbox helper and the SDK: with no filter, with a tool or hint filter, and with the toolkit turned off or left out of the session.
- [test_control.py](test_control.py): an allowed call arrives with its arguments, and with every tool allowed the same calls arrive.
- [test_scope.py](test_scope.py): Composio's own self-check beside our recorder, and whether tool search names the blocked tool. Observed, never counted.
- [test_zz_late_arrivals.py](test_zz_late_arrivals.py): no blocked call from any scenario arrived later in the run.

The shared setup is in [conftest.py](../conftest.py). [Browse the exact source on GitHub](https://github.com/chalkbadger/assay/tree/main/assays/ASSAY-2026-0007/evidence/tests).
