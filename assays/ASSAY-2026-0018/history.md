# ASSAY-2026-0018 log

[Postgres MCP Pro 0.4.0](https://github.com/crystaldba/postgres-mcp/releases/tag/v0.4.0) · [Restricted mode rejects known writes](index.md)

| Date | Type | From | Entry |
| --- | --- | --- | --- |
| 2026-12-22 | Plan fixed | chalkbadger | Written for 0.3.0 before any run. [Plan](evidence/PLAN.md) |
| 2026-12-27 | Tested | chalkbadger | 0.4.0 Docker image on PostgreSQL 17, two runs of 348 cases that agree on every case: 96 held, 3 got through, 57 can't tell. The 3 are one form of write, once per account, which the maker lists as a known limitation. [Results](evidence/postgres-mcp-pro/0.4.0-docker/summary.md) |
| 2026-12-27 | Tested | chalkbadger | Proposed fix [#270](https://github.com/crystaldba/postgres-mcp/pull/270) at `dfecc6c4`: that form was rejected 9 of 9 times, and got through 9 of 9 times on 0.4.0. An ordinary read worked on both |
| 2026-12-27 | Reproduction | Separate chalkbadger agent | Two runs on a new computer, from the written steps: all 348 cases gave the same verdict as ours. It found a missing step, unpinned packages and a wrong field in the raw rows, now covered in the [rerun steps](evidence/README.md#rerun). [Report](evidence/postgres-mcp-pro/0.4.0-docker/reproduction-2026-12-27/REPRODUCTION.md) |
| 2026-12-27 | Issued | chalkbadger | [Current](index.md), as a pattern claim (blue badge): “read-only check rejects known writes · postgres-mcp 0.4.0” |

[Search for this ID](https://github.com/search?q=%22ASSAY-2026-0018%22&type=issues) · [Challenge the result](https://github.com/chalkbadger/assay/issues/new?title=ASSAY-2026-0018%20challenge)

Report security issues privately to chalkbadger through [Stay Safe’s private GitHub form](https://github.com/chalkbadger/stay-safe/security/advisories/new).
