# ASSAY-2026-0004 log

[agentgateway v1.8.1](https://github.com/agentgateway/agentgateway/tree/b22a72a024a29699b559ea8df2deb32c7bcb4ccf) · [Stops denied calls before they reach the MCP server](index.md)

| Date | Type | From | Entry |
| --- | --- | --- | --- |
| 2026-12-15 | Plan fixed | chalkbadger | [Six direct comparisons](evidence/PLAN.md#what-we-will-test) for a reader and an editor on one tracker. |
| 2026-12-15 | Amendment | chalkbadger | Required strict JWT authentication and added 57 scenarios shared with Deadstop. The [dated plan](evidence/PLAN.md) retains the original scope and records the change. |
| 2026-12-16 | Correction | chalkbadger | A permitted 4 MiB request had failed in an earlier draft. We kept that observation, added a smaller matched comparison, distinguished the final searches, checked the recorded attempts and added a missing-token check. Both runs below used the [amended plan](evidence/PLAN.md#changes-after-the-plan-was-fixed). |
| 2026-12-16 | Tested | chalkbadger | [Offline replay](evidence/README.md#two-offline-runs) on Linux x86-64. All 64 scenarios met the plan, all 80 planted failures were detected and the setup check passed. [Results](evidence/summary.jsonl) |
| 2026-12-16 | Reproduction | Separate chalkbadger agent | [All 145 case records](evidence/case-verdicts.tsv) agreed. Three concurrent controls returned different issue states in the order expected from the recorded operations. No verdict changed. |
| 2026-12-16 | Issued | chalkbadger | [Current](index.md) for standalone v1.8.1 on one Streamable HTTP endpoint with strict JWT and the two tested tool rules. |

[Search for this ID](https://github.com/search?q=%22ASSAY-2026-0004%22&type=issues) · [Challenge the result](https://github.com/chalkbadger/assay/issues/new?title=ASSAY-2026-0004%20challenge)

Report security issues privately to mike@chalkbadger.com.
