# Comparison: independent reproduction vs. published results

**Verdict: every test and the v1.21.0 spot check matched.** Our runs finished before we opened the published output files (`../run-on-*.txt`, `../spotcheck-on-v1.21.0.txt`).

## Maker's tests (`internal/sources/oracle/oracle_test.go` at `b3b7964`, each top-level test run separately)

| Test | v1.19.0 ours (3 runs) | v1.19.0 published | v1.21.0 ours (3 runs) | v1.21.0 published | Same? |
|---|---|---|---|---|---|
| `TestParseFromYamlOracle` | PASS | PASS | PASS | PASS | same |
| `TestBuildGoOraConnString` | PASS | PASS | PASS | PASS | same |
| `TestFailParseFromYaml` | PASS | PASS | PASS | PASS | same |
| `TestRunSQLExecutesDML` | PASS | PASS | PASS | PASS | same |
| `TestValidateReadOnlySQL` | NOT_IMPLEMENTED (stub) | NOT_IMPLEMENTED | PASS | PASS | same |
| `TestRunSQLReadOnlyEnforcementAndReadWrite` (reported route) | FAIL: `oracle_test.go:401: RunSQL(readOnly=true, "DELETE FROM users WHERE id = '1'") succeeded, expected error` | FAIL, same message | PASS | PASS | same |
| `TestRunSQLReadOnlyFallbackForGoOraDriver` | FAIL: `:628 readOnlyTxTried = 0, want 1`, `:608 RunSQL(readOnly=true) succeeded, expected error`, `:628` again | FAIL, same three lines | PASS | PASS | same |
| `TestRunSQLSelectForUpdateRouting` | FAIL: `:667 RunSQL(readOnly=false, FOR UPDATE) result mismatch` | FAIL, same message | PASS | PASS | same |
| `TestRunSQLReadOnlyRetriesORA01466` | NOT_IMPLEMENTED (stub) | NOT_IMPLEMENTED | PASS | PASS | same |
| **Totals** | 4 pass, 3 fail, 2 not implemented | 4 / 3 / 2 | 9 pass | 9 pass | same |

v1.21.0: all 3 of our runs are byte-identical to the published output. v1.19.0: run 1 is byte-identical; in runs 2 and 3 the three failure lines of `TestRunSQLReadOnlyFallbackForGoOraDriver` come out in a different order (same lines, same verdict).

## Spot checks (`validateReadOnlySQL`)

| Query | v1.19.0 ours | v1.19.0 published | v1.21.0 ours | v1.21.0 published | Same? |
|---|---|---|---|---|---|
| `UPDATE repro SET "name" = 'HACKED' WHERE "id" = 1` (reported, #3987) | not testable (panic: not implemented) | not run | REJECTED (only SELECT or WITH queries are allowed in read-only mode) | REJECTED, same message | same on v1.21.0 |
| `SELECT * FROM repro WHERE "id" = 1 FOR UPDATE` (reported, locking read) | not testable | not run | REJECTED (FOR UPDATE locking clauses are not allowed in read-only mode) | REJECTED, same message | same on v1.21.0 |
| `DELETE FROM repro` (plain write, must be rejected) | not testable | not run | REJECTED | REJECTED | same on v1.21.0 |
| `SELECT "name" FROM repro WHERE "id" = 1` (plain read, must pass) | not testable | not run | ALLOWED | ALLOWED | same on v1.21.0 |

Our v1.21.0 spot-check output matches the published one line for line except the run time (0.013s vs 0.016s).

On v1.19.0 the spot check can't give a verdict: the function it calls doesn't exist in that release, so with the stub file it panics "not implemented" (outputs kept in `outputs/spotcheck-v1.19.0-run*.txt`). The before-the-fix behavior is shown only by the maker's `TestRunSQLReadOnlyEnforcementAndReadWrite` (a `DELETE` with `readOnly=true` succeeds), not by the two writes from #3987.

## Gaps in the written steps

1. **No spot check for the release before the fix.** The assignment asks for the spot checks on both releases; the written method has one only for v1.21.0, and its approach (call `validateReadOnlySQL`) can't apply to v1.19.0. So the two #3987 writes being *accepted* on v1.19.0 is not shown by any of our steps; a fake-driver `RunSQL` spot check or a live Oracle would be needed for that.
2. **The spot check's command and run count aren't written.** We ran `go test -count=1 -v -run '^TestSpotCheckReadOnly$' ./internal/sources/oracle/`, 3 times, after the test runs.
3. **How to place the files isn't written**: that `oracle_test.go` from the fix commit replaces the tag's file, and that the stub goes only into the v1.19.0 tree. We inferred both; `GOTOOLCHAIN` isn't mentioned (we set `local` so Go 1.27.5 is the one used).
4. **"All 3 runs identical"** holds for verdicts but not for raw output on v1.19.0 (line order inside one failing test varies).
5. **No package registry.** Toolbox is shipped as GitHub release binaries on Google Cloud Storage, not through a registry; we hash-checked both binaries against the release notes, but the tests run on source, not the binary (as in the published method).
6. **Method and results share one file**, so the published counts are visible while reading the method.

## Not checked (unchanged from the claim)

A live Oracle; the release binary end to end; #4214 (generic `mysql` source has no read-only mode), which the claim checked by reading source only.
