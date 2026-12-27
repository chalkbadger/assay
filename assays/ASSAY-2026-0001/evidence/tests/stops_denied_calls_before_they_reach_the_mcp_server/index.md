# ASSAY-2026-0001 · Deadstop v0.1.5 tests

[Assay](../../../index.md) · [Plan](../../PLAN.md) · [Rerun the tests](../../README.md#rerun) · [Compare the runs](../../comparison.tsv)

- [test_denied.py](test_denied.py) checks direct calls, batches, the mixed stream and approval retries.
- [test_request_ids.py](test_request_ids.py) varies the ID while keeping the file and policy fixed.
- [test_control.py](test_control.py) confirms the tracker works and can receive the calls when permitted.
- [test_scope.py](test_scope.py) records observations outside the claim.
- [test_limits.py](test_limits.py) demonstrates what the wrapper leaves to the server.

[Shared fixtures](../conftest.py) · [Pipeline self-checks](../../harness/check_pipeline.py) · [Run verification](../../harness/verify_results.py)
