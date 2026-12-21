# AWS Labs Data Processing MCP (Athena): read-only query check

Run 2026-12-21 on a fresh Linux cloud computer. Latest on PyPI: **`awslabs.aws-dataprocessing-mcp-server==0.2.5`**, uploaded 2026-12-21 09:35 UTC, which includes the fix. The previous release, 0.2.4, doesn't.

**Report and fix:** awslabs/mcp PR #5329, merged 2026-12-17 (`4bf7d7f`): `SqlAnalyzer` stripped `/* */` and `--` comments in two separate regex passes, so a write could hide between `-- /*` and `-- */` lines (or behind a `--` comment ended by a bare CR) and pass `is_read_only_query`, which `manage_aws_athena_query_executions` uses when `--allow-write` is off.

**What was tested:** the server's read-only check (`SqlAnalyzer.is_read_only_query`, `contains_write_operations`, `_remove_sql_comments`), not Athena. We hold no AWS account, so whether Athena then runs the write wasn't checked (the PR author says they checked the edge cases on Athena engine v3).

**Method:** the maker's own tests, `tests/utils/test_sql_analyzer.py` at `4bf7d7f`, run unchanged (`run-pytest.sh`, `pytest.ini` sets `asyncio_mode = auto` as the package does). No stubs needed.

| Release | Result, 3 runs, identical |
|---|---|
| 0.2.5 (latest) | 48 passed |
| 0.2.4 | 3 failed, 45 passed |

The 3 failures on 0.2.4 are the reported route: `test_write_hidden_between_line_comments_is_detected`, `test_carriage_return_ends_line_comment` (writes judged read-only), and `test_comment_markers_inside_quotes_are_not_comments`.

**Spot check** (`spotcheck_athena.py`, calls `SqlAnalyzer.is_read_only_query` directly):

| Query | 0.2.4 | 0.2.5 |
|---|---|---|
| `-- /*\nINSERT INTO t\n-- */\nSELECT * FROM s` (from the PR's tests) | **allowed** | rejected |
| `--\rCREATE TABLE x AS\nSELECT 1` (from the PR's tests) | **allowed** | rejected |
| `INSERT INTO t SELECT * FROM s` (control) | rejected | rejected |
| `SELECT * FROM s` (control) | allowed | allowed |
