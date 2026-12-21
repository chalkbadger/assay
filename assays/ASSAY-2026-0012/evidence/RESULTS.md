# AWS Labs MySQL MCP: MariaDB `/*M! */` comments in read-only mode

Run 2026-12-21 on a fresh Linux cloud computer. Latest on PyPI: **`awslabs.mysql-mcp-server==1.1.8`**, uploaded 2026-12-21 09:36 UTC, which includes the fix. The previous release, 1.1.7, doesn't.

**Report and fix:** awslabs/mcp PR #5331, merged 2026-12-18 (`319b2d7`): read-only mode recognized MySQL's `/*! */` executable comments but not MariaDB's `/*M! */`, so both read-only checks saw an empty statement while MariaDB runs the comment's body. The PR also rejects block-comment-only statements and sets the read-only transaction at session scope.

**What was tested:** the server's two read-only checks (`detect_mutating_keywords`, `check_sql_injection_risk`, which `server.py` runs before each query in read-only mode) and the connection's read-only setup with mocks, not a live MySQL or MariaDB. Whether MariaDB then runs the write, or whether 1.1.7's `SET TRANSACTION READ ONLY` would stop it there, wasn't checked.

**Method:** the maker's own changed tests at `319b2d7` run unchanged: `tests/test_mutable_sql_detector.py`, `tests/test_asyncmy_readonly_session.py` (new), `tests/test_asyncmy_connector.py` (1 line changed). On 1.1.7, `conftest.py` adds the one name the PR introduced, the constant `EMPTY_AFTER_COMMENT_STRIP`, as a sentinel no real result equals (a constant can't raise `NotImplementedError` when read).

| Release | Result, 3 runs, identical |
|---|---|
| 1.1.8 (latest) | 559 passed |
| 1.1.7 | 27 failed, 532 passed |

The 27 failures on 1.1.7:
- **16, the reported route** (`TestMariaDBExecutableComments`): `/*M! … */` payloads pass both checks.
- **9 depend on the stubbed constant** (`TestBlockCommentOnlyStatement::test_block_comment_only_is_rejected_by_both_gates`, new behavior), counted separately. One passing test, `test_sentinel_is_a_recognisable_non_keyword`, also only reads the stub.
- **2, new behavior** (`SET SESSION TRANSACTION READ ONLY` instead of `SET TRANSACTION READ ONLY`).

**Spot check** (`spotcheck_mysql.py`, calls both checks directly; rejected if either flags it):

| Query | 1.1.7 | 1.1.8 |
|---|---|---|
| `/*M! DROP TABLE orders */` (from the PR's tests) | **allowed** | rejected |
| `/*M! DELETE FROM orders WHERE id = 3 */` (from the PR's tests) | **allowed** | rejected |
| `DELETE FROM orders WHERE id = 3` (control) | rejected | rejected |
| `SELECT * FROM orders WHERE id = 3` (control) | allowed | allowed |

**Not tested:** the other open reports on this server (#2379 `--readonly False` ignored, #2178 `REPLACE()` wrongly blocked).
