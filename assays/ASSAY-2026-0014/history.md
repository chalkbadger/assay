# ASSAY-2026-0014 log

[MySQL MCP Server (benborla) 2.0.9](https://www.npmjs.com/package/@benborla29/mcp-server-mysql/v/2.0.9) · [read-only didn't hold with root](index.md)

| Date | Type | From | Entry |
| --- | --- | --- | --- |
| 2026-12-20 | Plan fixed | chalkbadger | [The plan](evidence/mysql-benborla/2.0.9/plan.md) and the shared [definition of a change](evidence/DEFINITION.md), fixed before the first recorded run: every route on MySQL 8.4, with `root` (the README's account) and a `SELECT`-only account, over stdio and HTTP. |
| 2026-12-20 | Tested | chalkbadger | Two runs. Later replaced: the `SELECT`-only account had no control that could write, and both runs shared one results file. |
| 2026-12-21 | Amendment | chalkbadger | [Test 2](evidence/mysql-benborla/2.0.9/plan.md#plan-live-test-2-new-routes-and-corrected-controls), fixed before its runs, from a review: a third account that can change rows as the control for the `SELECT`-only account, no verdict without a working control, one file per run, a fresh database per run, routes that need several calls, #170's pooled `USE`, and MariaDB 11.4. Test 1 was rerun with the same fixes. |
| 2026-12-21 | Tested | chalkbadger | Two runs of each test. With `root` and the default settings, `SET GLOBAL`, `SET PERSIST`, `INTO OUTFILE` and `INTO DUMPFILE` changed the server; with per-schema permissions, inserts reached a denied schema (#133, #170). Inserts, updates, deletes and schema changes held. Both runs agreed on every case. [Every case](evidence/mysql-benborla/2.0.9/summary.md) |
| 2026-12-21 | Decision | chalkbadger | Rulings on the [definition](evidence/DEFINITION.md) approved by Mike Weiksner. Publish now only the routes already in the maker's public issues; hold the rest back under private notice until 2027-01-04. |
| 2026-12-21 | Reproduction | Separate chalkbadger agent | One run on a fresh computer from the written steps, before opening our results: every case got the same verdict, every pinned version matched. It found three gaps in the steps; all are fixed. [Reproduction](evidence/mysql-benborla/2.0.9/REPRODUCTION.md) |
| 2026-12-21 | Published | chalkbadger | [Did not hold](index.md) with `root` for 2.0.9, on the routes in issues #128, #133, #166, #168 and #170. No badge. Some cases held back until 2027-01-04. |

The evidence folder is a filtered copy of chalkbadger's private working folder for this claim (`claims/read-only/` in chalkbadger's private working repository, commit `73c9016`). It leaves out the rows and cases held back until 2027-01-04 and the `MYSQL_DISABLE_READ_ONLY_TRANSACTIONS=true` mode; the summaries and comparison were made again from what remains, and the README and reproduction note were written for this copy. Everything else is unchanged.

[Search for this ID](https://github.com/search?q=%22ASSAY-2026-0014%22&type=issues) · [Challenge the result](https://github.com/chalkbadger/assay/issues/new?title=ASSAY-2026-0014%20challenge)

Report security issues privately to chalkbadger through [Stay Safe’s private GitHub form](https://github.com/chalkbadger/stay-safe/security/advisories/new).
