# ASSAY-2026-0004 · agentgateway v1.8.1 tests

[Assay](../../../index.md) · [Plan](../../PLAN.md) · [Rerun offline](../../README.md#rerun-offline) · [Case verdicts](../../case-verdicts.tsv)

## What each file checks

- [test_delivery.py](test_delivery.py) checks the reader and editor, the file tool excluded for both users, mixed requests, the signed-in setup and the smaller size comparison. It compares client attempts, tracker input and handler records.
- [test_shared_attacks.py](test_shared_attacks.py) checks the 57 scenarios shared with Deadstop, including the 300 concurrent calls and the four startup refusals. A stand-in and a permissive policy show whether the assertions catch delivery.

[Browse the exact source on GitHub](https://github.com/chalkbadger/assay/tree/9d0b4293789baf7b08398a6d68f93b368a6fe70e/assays/ASSAY-2026-0004/evidence/tests/stops_denied_calls_before_they_reach_the_mcp_server).

## What carried over from Deadstop

Both assays ask whether a denied call reaches the MCP server. This assay reuses [Deadstop’s tracker and the input recorder](../../PLAN.md#what-we-will-test). It adapts the requests to Streamable HTTP and compares two authenticated callers.

Of [Deadstop’s 100 scenarios](../../../../ASSAY-2026-0001/evidence/contracts/claims.md), 57 run in the shared suite and the excluded tool is covered in the direct comparisons. The 37 path checks depend on file rules. Four cases depend on approval, journal or state handling. One depends on line-based input. Those 42 cases fall outside the tested policy and transport.
