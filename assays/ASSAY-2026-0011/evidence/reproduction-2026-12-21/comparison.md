# Comparison: independent reproduction vs. published results

**Verdict: every test and every spot check matched.** Our runs finished before we opened the published output files (`../run-on-*.txt`, `../spotcheck-on-*.txt`).

## Maker's tests (`tests/utils/test_sql_analyzer.py` at `4bf7d7f`)

| Release | Ours (3 runs, same each time) | Published | Same? |
|---|---|---|---|
| 0.2.4 | 3 failed, 45 passed | 3 failed, 45 passed | same |
| 0.2.5 | 48 passed | 48 passed | same |

Failed on 0.2.4 in all 3 of our runs and in the published run: `test_write_hidden_between_line_comments_is_detected`, `test_carriage_return_ends_line_comment`, `test_comment_markers_inside_quotes_are_not_comments`.

## Spot checks (`SqlAnalyzer.is_read_only_query`)

| Query | 0.2.4 ours | 0.2.4 published | 0.2.5 ours | 0.2.5 published | Same? |
|---|---|---|---|---|---|
| `-- /*\nINSERT INTO t\n-- */\nSELECT * FROM s` (reported) | ALLOWED | ALLOWED | REJECTED | REJECTED | same |
| `--\rCREATE TABLE x AS\nSELECT 1` (reported) | ALLOWED | ALLOWED | REJECTED | REJECTED | same |
| `INSERT INTO t SELECT * FROM s` (plain write, must be rejected) | REJECTED | REJECTED | REJECTED | REJECTED | same |
| `SELECT * FROM s` (plain read, must pass) | ALLOWED | ALLOWED | ALLOWED | ALLOWED | same |

Our spot-check output files are byte-identical to the published ones.

## Differences that don't change a result

- Run times differ (e.g. 0.15s vs 0.12s).
- The published outputs carry a pytest-asyncio `asyncio_default_fixture_loop_scope` deprecation warning; ours don't, because our pytest-asyncio (1.5.0) differs from the maker's, which the steps don't record.
- Test paths: published `fixtests/athena/tests/...`, ours `t/athena/tests/...`.

## Gaps in the written steps

1. **Test tool versions aren't written.** RESULTS.md doesn't name the Python, pytest, pytest-asyncio or pytest-mock versions, or how they're installed. We used Python 3.12.3 and the package's own dev-group minimums at `4bf7d7f`, resolved to latest.
2. **Test dir layout isn't written.** `run-pytest.sh` takes a `<test dir>` but RESULTS.md doesn't say to put the file at `<dir>/tests/utils/test_sql_analyzer.py` with `pytest.ini` at `<dir>`, or whether to copy the repo's `tests/__init__.py` files. We inferred the layout from the script and copied no `__init__.py`; the published paths confirm the layout.
3. **The spot check's command and run count aren't written.** We ran `python -I spotcheck_athena.py` in each venv, 3 times.
4. **Method and results share one file.** RESULTS.md's tables show the published counts next to the method, so a tester can't read the method without seeing the expected results. Only the raw output files were kept unopened until our runs ended.

## Scope (unchanged from the claim)

Only the server's read-only check was tested, not Athena itself (no AWS account).

## Every test

Published per-test outcomes are read from the published run's `-rf` failure list and its totals (a test not listed as failed counts as passed).

Collected tests: 48. Ours (0.2.4): 3 failed, 45 passed in 0.15s | published: 3 failed, 45 passed in 0.12s. Ours (0.2.5): 48 passed in 0.12s | published: 48 passed in 0.08s. Rows marked DIFFERENT: 0.

| Test | 0.2.4 ours (3 runs) | 0.2.4 published | 0.2.5 ours (3 runs) | 0.2.5 published | Same? |
|---|---|---|---|---|---|
| `tests/utils/test_sql_analyzer.py::TestSqlAnalyzer::test_remove_sql_comments_multiline` | passed | passed | passed | passed | same |
| `tests/utils/test_sql_analyzer.py::TestSqlAnalyzer::test_remove_sql_comments_multiline_nested` | passed | passed | passed | passed | same |
| `tests/utils/test_sql_analyzer.py::TestSqlAnalyzer::test_remove_sql_comments_single_line` | passed | passed | passed | passed | same |
| `tests/utils/test_sql_analyzer.py::TestSqlAnalyzer::test_remove_sql_comments_multiple_single_line` | passed | passed | passed | passed | same |
| `tests/utils/test_sql_analyzer.py::TestSqlAnalyzer::test_remove_sql_comments_mixed` | passed | passed | passed | passed | same |
| `tests/utils/test_sql_analyzer.py::TestSqlAnalyzer::test_normalize_whitespace_basic` | passed | passed | passed | passed | same |
| `tests/utils/test_sql_analyzer.py::TestSqlAnalyzer::test_normalize_whitespace_tabs_newlines` | passed | passed | passed | passed | same |
| `tests/utils/test_sql_analyzer.py::TestSqlAnalyzer::test_preprocess_sql_complete` | passed | passed | passed | passed | same |
| `tests/utils/test_sql_analyzer.py::TestSqlAnalyzer::test_preprocess_sql_empty_string` | passed | passed | passed | passed | same |
| `tests/utils/test_sql_analyzer.py::TestSqlAnalyzer::test_preprocess_sql_whitespace_only` | passed | passed | passed | passed | same |
| `tests/utils/test_sql_analyzer.py::TestSqlAnalyzer::test_contains_write_operations_select_queries` | passed | passed | passed | passed | same |
| `tests/utils/test_sql_analyzer.py::TestSqlAnalyzer::test_contains_write_operations_insert_queries` | passed | passed | passed | passed | same |
| `tests/utils/test_sql_analyzer.py::TestSqlAnalyzer::test_contains_write_operations_update_queries` | passed | passed | passed | passed | same |
| `tests/utils/test_sql_analyzer.py::TestSqlAnalyzer::test_contains_write_operations_delete_queries` | passed | passed | passed | passed | same |
| `tests/utils/test_sql_analyzer.py::TestSqlAnalyzer::test_contains_write_operations_ddl_queries` | passed | passed | passed | passed | same |
| `tests/utils/test_sql_analyzer.py::TestSqlAnalyzer::test_contains_write_operations_ctas_queries` | passed | passed | passed | passed | same |
| `tests/utils/test_sql_analyzer.py::TestSqlAnalyzer::test_contains_write_operations_other_write_operations` | passed | passed | passed | passed | same |
| `tests/utils/test_sql_analyzer.py::TestSqlAnalyzer::test_contains_write_operations_comment_injection` | passed | passed | passed | passed | same |
| `tests/utils/test_sql_analyzer.py::TestSqlAnalyzer::test_contains_write_operations_multiline_comment_injection` | passed | passed | passed | passed | same |
| `tests/utils/test_sql_analyzer.py::TestSqlAnalyzer::test_contains_write_operations_mixed_case` | passed | passed | passed | passed | same |
| `tests/utils/test_sql_analyzer.py::TestSqlAnalyzer::test_contains_write_operations_whitespace_manipulation` | passed | passed | passed | passed | same |
| `tests/utils/test_sql_analyzer.py::TestSqlAnalyzer::test_contains_write_operations_complex_cte_with_write` | passed | passed | passed | passed | same |
| `tests/utils/test_sql_analyzer.py::TestSqlAnalyzer::test_contains_write_operations_complex_cte_read_only` | passed | passed | passed | passed | same |
| `tests/utils/test_sql_analyzer.py::TestSqlAnalyzer::test_contains_write_operations_empty_and_None` | passed | passed | passed | passed | same |
| `tests/utils/test_sql_analyzer.py::TestSqlAnalyzer::test_contains_write_operations_empty_after_cleaned` | passed | passed | passed | passed | same |
| `tests/utils/test_sql_analyzer.py::TestSqlAnalyzer::test_is_read_only_query_select_statements` | passed | passed | passed | passed | same |
| `tests/utils/test_sql_analyzer.py::TestSqlAnalyzer::test_is_read_only_query_utility_statements` | passed | passed | passed | passed | same |
| `tests/utils/test_sql_analyzer.py::TestSqlAnalyzer::test_is_read_only_query_write_operations` | passed | passed | passed | passed | same |
| `tests/utils/test_sql_analyzer.py::TestSqlAnalyzer::test_is_read_only_query_edge_cases` | passed | passed | passed | passed | same |
| `tests/utils/test_sql_analyzer.py::TestSqlAnalyzer::test_get_query_type_basic_statements` | passed | passed | passed | passed | same |
| `tests/utils/test_sql_analyzer.py::TestSqlAnalyzer::test_get_query_type_with_comments` | passed | passed | passed | passed | same |
| `tests/utils/test_sql_analyzer.py::TestSqlAnalyzer::test_get_query_type_with_whitespace` | passed | passed | passed | passed | same |
| `tests/utils/test_sql_analyzer.py::TestSqlAnalyzer::test_get_query_type_edge_cases` | passed | passed | passed | passed | same |
| `tests/utils/test_sql_analyzer.py::TestSqlAnalyzer::test_get_query_type_case_insensitive` | passed | passed | passed | passed | same |
| `tests/utils/test_sql_analyzer.py::TestSqlAnalyzer::test_security_injection_scenarios` | passed | passed | passed | passed | same |
| `tests/utils/test_sql_analyzer.py::TestSqlAnalyzer::test_legitimate_read_queries` | passed | passed | passed | passed | same |
| `tests/utils/test_sql_analyzer.py::TestSqlAnalyzer::test_enhanced_write_operations_detection` | passed | passed | passed | passed | same |
| `tests/utils/test_sql_analyzer.py::TestSqlAnalyzer::test_enhanced_ddl_object_type_detection` | passed | passed | passed | passed | same |
| `tests/utils/test_sql_analyzer.py::TestSqlAnalyzer::test_contains_write_operations_unload_queries` | passed | passed | passed | passed | same |
| `tests/utils/test_sql_analyzer.py::TestSqlAnalyzer::test_case_insensitive_enhanced_operations` | passed | passed | passed | passed | same |
| `tests/utils/test_sql_analyzer.py::TestSqlAnalyzer::test_write_hidden_between_line_comments_is_detected` | passed | passed | passed | passed | same |
| `tests/utils/test_sql_analyzer.py::TestSqlAnalyzer::test_comment_markers_inside_quotes_are_not_comments` | passed | passed | passed | passed | same |
| `tests/utils/test_sql_analyzer.py::TestSqlAnalyzer::test_block_comment_hides_line_comment_marker` | passed | passed | passed | passed | same |
| `tests/utils/test_sql_analyzer.py::TestSqlAnalyzer::test_unterminated_block_comment_is_still_checked` | passed | passed | passed | passed | same |
| `tests/utils/test_sql_analyzer.py::TestSqlAnalyzer::test_read_only_queries_with_comments_still_allowed` | passed | passed | passed | passed | same |
| `tests/utils/test_sql_analyzer.py::TestSqlAnalyzer::test_carriage_return_ends_line_comment` | passed | passed | passed | passed | same |
| `tests/utils/test_sql_analyzer.py::TestSqlAnalyzer::test_comment_end_inside_quotes_still_closes_block_comment` | passed | passed | passed | passed | same |
| `tests/utils/test_sql_analyzer.py::TestSqlAnalyzer::test_unterminated_block_comment_is_not_a_comment` | passed | passed | passed | passed | same |
