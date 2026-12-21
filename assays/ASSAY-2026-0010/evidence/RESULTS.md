# Google MCP Toolbox for Databases: Oracle `readOnly: true`

Run 2026-12-21 on a fresh Linux cloud computer. Latest release: **v1.21.0** (2026-12-18). Release binary checked: `toolbox version 1.21.0+binary.linux.amd64.546b0a3`, the same commit as the `v1.21.0` tag, whose source the tests ran against.

**Report:** googleapis/mcp-toolbox#3987 (open): an Oracle tool with `readOnly: true` still runs and commits `UPDATE`/`INSERT`/`DELETE`; `readOnly` only chose `QueryContext` over `ExecContext`.
**Fix:** PR #4547, merged 2026-12-10 (`b3b7964`), first shipped in **v1.20.0** (v1.19.0 doesn't have it). The issue is still open.

**What was tested:** the Oracle source's read-only handling in Go unit tests (fake database driver), not a live Oracle database. The PR's integration tests (`tests/oracle/…`) need a running Oracle and weren't run.

**Method:** the maker's own unit tests, `internal/sources/oracle/oracle_test.go` at the fix commit (identical to the file at v1.21.0), run unchanged with Go 1.27.5, each top-level test separately (`run-toolbox-tests.sh`), 3 runs each.

| Release | Passed | Failed | Not implemented (stub) |
|---|---|---|---|
| v1.21.0 (latest) | 9 | 0 | 0 |
| v1.19.0 (last before the fix) | 4 | 3 | 2 |

All 3 runs identical on both. On v1.19.0, `stubs_v1.19.0_test.go` only adds the three helpers the PR introduced (`validateReadOnlySQL`, `isQuerySQL`, `queryReadOnly`), each panicking "not implemented"; the 2 tests that call them are counted separately. Of the 3 real failures, the reported route is `TestRunSQLReadOnlyEnforcementAndReadWrite`: `RunSQL(readOnly=true, "DELETE FROM users WHERE id = '1'") succeeded, expected error`. The other two test new behavior (the go-ora read-only transaction fallback and `FOR UPDATE` routing when writes are on).

**Spot check on v1.21.0** (`spotcheck_test.go`, calls `validateReadOnlySQL` directly):

| Query | Rejected in read-only? |
|---|---|
| `UPDATE repro SET "name" = 'HACKED' WHERE "id" = 1` (from #3987) | yes |
| `SELECT * FROM repro WHERE "id" = 1 FOR UPDATE` (locking read, from #3987) | yes |
| `DELETE FROM repro` (control) | yes |
| `SELECT "name" FROM repro WHERE "id" = 1` (control) | no (allowed) |

v1.19.0 has no read-only check to call: `RunSQL` sends the statement through `ExecContext` or `QueryContext` depending on `readOnly` and nothing else (`internal/sources/oracle/oracle.go:145-162` at v1.19.0).

**Also listed, not a bug fix:** #4214 (open feature request): the generic `mysql` source has no read-only mode. Still true in v1.21.0: `internal/sources/mysql/mysql.go:95` `IsReadOnly()` returns `false`, and there is no `readOnly` field. Checked by reading the source only.

**Not tested:** a live Oracle or MySQL database; the release binary end to end; other Toolbox sources.
