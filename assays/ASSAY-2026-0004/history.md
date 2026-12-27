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
| 2026-12-16 | Separate test | chalkbadger | A [separately planned, broader test](evidence/separate-test-2026-12-16/README.md) of the same claim on v1.8.1 found no denied call reaching the server: 82 of 82 claim scenarios in three runs, each shown to fail under a planted failure, and a separate agent reproduced it with the network cut. It also covered the legacy SSE transport, session reuse across routes and the two published advisories (GHSA-qm3r-hhvc-62cp, GHSA-mvgg-jvj2-4frq). Its plan was fixed separately on December 15. It doesn't change this assay's verdict or setup; widening the setup to SSE would be a visible extension. Its 4 MiB permitted request was refused by the 2 MiB body limit, as recorded above. |
| 2026-12-22 | Addition | chalkbadger | [What you'll see](evidence/what-you-see-2026-12-22/README.md) when a call is denied, from the maker's own example on v1.8.1, three runs: the caller gets HTTP 400 `unknown resource`, the default access log records `reason=Authorization` and `error="mcp: authorization denied for tool: get-env"`, and the denied call never reached the MCP server. The same steps on the v1.9.0-alpha.1 prerelease, with its tool-list cache on, gave the same results. On v1.8.1 a tool name containing a line break added a fake allowed line to the default text log but not to the JSON log. This doesn't change the verdict, setup or badge. |

[Search for this ID](https://github.com/search?q=%22ASSAY-2026-0004%22&type=issues) · [Challenge the result](https://github.com/chalkbadger/assay/issues/new?title=ASSAY-2026-0004%20challenge)

Report security issues privately to chalkbadger through [Stay Safe’s private GitHub form](https://github.com/chalkbadger/stay-safe/security/advisories/new).
