# Comparison: independent reproduction vs. published results

**Verdict: every test and every spot check matched.** Our runs finished before we opened the published output files (`../run-on-*.txt`, `../spotcheck-on-*.txt`).

## Maker's tests (three changed test files at `319b2d7`)

| Release | Ours (3 runs, same each time) | Published | Same? |
|---|---|---|---|
| 1.1.7 | 27 failed, 532 passed | 27 failed, 532 passed | same |
| 1.1.8 | 559 passed | 559 passed | same |

The 27 failures on 1.1.7 are the same tests as published, split the same way:
- 16 in `TestMariaDBExecutableComments` (the reported route);
- 9 in `TestBlockCommentOnlyStatement::test_block_comment_only_is_rejected_by_both_gates`, each failing on `assert detect_mutating_keywords(sql) == [EMPTY_AFTER_COMMENT_STRIP]` against our conftest's sentinel (all 9 failure messages show `<NotImplemented: not in released 1.1.7>`), so they test new behavior, not the reported route;
- 2 on `SET SESSION TRANSACTION READ ONLY` (`test_asyncmy_connector.py::...::test_execute_query_readonly_sets_transaction`, `test_asyncmy_readonly_session.py::...::test_readonly_is_session_scoped_and_set_before_transaction`).

## Spot checks (`detect_mutating_keywords` + `check_sql_injection_risk`; rejected if either flags it)

| Query | 1.1.7 ours | 1.1.7 published | 1.1.8 ours | 1.1.8 published | Same? |
|---|---|---|---|---|---|
| `/*M! DROP TABLE orders */` (reported) | ALLOWED | ALLOWED | REJECTED | REJECTED | same |
| `/*M! DELETE FROM orders WHERE id = 3 */` (reported) | ALLOWED | ALLOWED | REJECTED | REJECTED | same |
| `DELETE FROM orders WHERE id = 3` (plain write, must be rejected) | REJECTED | REJECTED | REJECTED | REJECTED | same |
| `SELECT * FROM orders WHERE id = 3` (plain read, must pass) | ALLOWED | ALLOWED | ALLOWED | ALLOWED | same |

Our spot-check output files are byte-identical to the published ones.

## Differences that don't change a result

- Run times differ (e.g. 2.30s vs 1.65s on 1.1.8).
- The published outputs carry a pytest-asyncio deprecation warning; ours don't, because our pytest-asyncio (1.5.0) differs from the maker's, which the steps don't record.
- Test paths: published `fixtests/mysql/tests/...`, ours `t/mysql-<v>/tests/...`.

## Gaps in the written steps

1. **Test tool versions aren't written** (Python, pytest, pytest-asyncio, pytest-mock, how installed). We used Python 3.12.3 and the package's dev-group minimums at `319b2d7`, resolved to latest.
2. **Test dir layout isn't written**: where the three test files, `pytest.ini` and `conftest.py` go, and whether to copy the repo's own `tests/conftest.py` and `tests/__init__.py`. The repo's `tests/conftest.py` raises at collection unless an RDS CA bundle exists relative to the source tree, so it can't be used against an installed wheel as written; we left it and `__init__.py` out and put our `conftest.py` at the test dir root.
3. **Whether `conftest.py` applies to 1.1.8 isn't explicit** ("On 1.1.7, ..."). We used it only on 1.1.7; on 1.1.8 the guard makes it a no-op anyway.
4. **The spot check's command and run count aren't written.** We ran `python -I spotcheck_mysql.py` in each venv, 3 times.
5. **Method and results share one file**, so the published counts are visible while reading the method.

## Scope (unchanged from the claim)

Only the server's two read-only checks and the connection's read-only setup (mocked) were tested, not a live MySQL or MariaDB.

## Every test

Published per-test outcomes are read from the published run's `-rf` failure list and its totals (a test not listed as failed counts as passed).

Collected tests: 559. Ours (1.1.7): 27 failed, 532 passed in 2.87s | published: 27 failed, 532 passed in 2.82s. Ours (1.1.8): 559 passed in 2.30s | published: 559 passed in 1.65s. Rows marked DIFFERENT: 0.

| Test | 1.1.7 ours (3 runs) | 1.1.7 published | 1.1.8 ours (3 runs) | 1.1.8 published | Same? |
|---|---|---|---|---|---|
| `tests/test_asyncmy_connector.py::TestAsyncmyPoolConnectionInit::test_basic_init` | passed | passed | passed | passed | same |
| `tests/test_asyncmy_connector.py::TestAsyncmyPoolConnectionInit::test_iam_auth_init` | passed | passed | passed | passed | same |
| `tests/test_asyncmy_connector.py::TestAsyncmyPoolConnectionInit::test_iam_auth_requires_db_user` | passed | passed | passed | passed | same |
| `tests/test_asyncmy_connector.py::TestAsyncmyPoolConnectionInit::test_custom_pool_sizes` | passed | passed | passed | passed | same |
| `tests/test_asyncmy_connector.py::TestAsyncmyPoolConnectionInit::test_default_port_3306` | passed | passed | passed | passed | same |
| `tests/test_asyncmy_connector.py::TestAsyncmyPoolConnectionInitializePool::test_initialize_pool_with_secret` | passed | passed | passed | passed | same |
| `tests/test_asyncmy_connector.py::TestAsyncmyPoolConnectionInitializePool::test_initialize_pool_with_iam` | passed | passed | passed | passed | same |
| `tests/test_asyncmy_connector.py::TestAsyncmyPoolConnectionInitializePool::test_initialize_pool_idempotent` | passed | passed | passed | passed | same |
| `tests/test_asyncmy_connector.py::TestAsyncmyPoolConnectionExecuteQuery::test_execute_query_simple` | passed | passed | passed | passed | same |
| `tests/test_asyncmy_connector.py::TestAsyncmyPoolConnectionExecuteQuery::test_execute_query_readonly_sets_transaction` | passed | passed | passed | passed | same |
| `tests/test_asyncmy_connector.py::TestAsyncmyPoolConnectionExecuteQuery::test_execute_query_raises_without_pool` | passed | passed | passed | passed | same |
| `tests/test_asyncmy_connector.py::TestAsyncmyPoolConnectionParameterConversion::test_convert_parameters_string` | passed | passed | passed | passed | same |
| `tests/test_asyncmy_connector.py::TestAsyncmyPoolConnectionParameterConversion::test_convert_parameters_long` | passed | passed | passed | passed | same |
| `tests/test_asyncmy_connector.py::TestAsyncmyPoolConnectionParameterConversion::test_convert_parameters_double` | passed | passed | passed | passed | same |
| `tests/test_asyncmy_connector.py::TestAsyncmyPoolConnectionParameterConversion::test_convert_parameters_boolean` | passed | passed | passed | passed | same |
| `tests/test_asyncmy_connector.py::TestAsyncmyPoolConnectionParameterConversion::test_convert_parameters_blob` | passed | passed | passed | passed | same |
| `tests/test_asyncmy_connector.py::TestAsyncmyPoolConnectionParameterConversion::test_convert_parameters_null` | passed | passed | passed | passed | same |
| `tests/test_asyncmy_connector.py::TestAsyncmyPoolConnectionParameterConversion::test_convert_parameters_multiple` | passed | passed | passed | passed | same |
| `tests/test_asyncmy_connector.py::TestAsyncmyPoolConnectionNamedToPositional::test_single_param` | passed | passed | passed | passed | same |
| `tests/test_asyncmy_connector.py::TestAsyncmyPoolConnectionNamedToPositional::test_multiple_params` | passed | passed | passed | passed | same |
| `tests/test_asyncmy_connector.py::TestAsyncmyPoolConnectionNamedToPositional::test_repeated_param` | passed | passed | passed | passed | same |
| `tests/test_asyncmy_connector.py::TestAsyncmyPoolConnectionNamedToPositional::test_no_params` | passed | passed | passed | passed | same |
| `tests/test_asyncmy_connector.py::TestAsyncmyPoolConnectionNamedToPositional::test_missing_param_returns_none` | passed | passed | passed | passed | same |
| `tests/test_asyncmy_connector.py::TestAsyncmyPoolConnectionClose::test_close_pool` | passed | passed | passed | passed | same |
| `tests/test_asyncmy_connector.py::TestAsyncmyPoolConnectionClose::test_close_when_no_pool` | passed | passed | passed | passed | same |
| `tests/test_asyncmy_connector.py::TestAsyncmyPoolConnectionPoolStats::test_pool_stats_no_pool` | passed | passed | passed | passed | same |
| `tests/test_asyncmy_connector.py::TestAsyncmyPoolConnectionPoolStats::test_pool_stats_with_pool` | passed | passed | passed | passed | same |
| `tests/test_asyncmy_connector.py::TestAsyncmyPoolConnectionCheckExpiry::test_check_expiry_not_expired` | passed | passed | passed | passed | same |
| `tests/test_asyncmy_connector.py::TestAsyncmyPoolConnectionCheckExpiry::test_check_expiry_expired` | passed | passed | passed | passed | same |
| `tests/test_asyncmy_connector.py::TestAsyncmyPoolConnectionGetCredentials::test_get_credentials_test_mode` | passed | passed | passed | passed | same |
| `tests/test_asyncmy_connector.py::TestAsyncmyPoolConnectionGetCredentials::test_get_credentials_from_secret_manager` | passed | passed | passed | passed | same |
| `tests/test_asyncmy_connector.py::TestAsyncmyPoolConnectionGetCredentials::test_get_credentials_missing_username` | passed | passed | passed | passed | same |
| `tests/test_asyncmy_connector.py::TestAsyncmyPoolConnectionGetCredentials::test_get_credentials_missing_password` | passed | passed | passed | passed | same |
| `tests/test_asyncmy_connector.py::TestAsyncmyPoolConnectionGetCredentials::test_get_credentials_no_secret_string` | passed | passed | passed | passed | same |
| `tests/test_asyncmy_connector.py::TestAsyncmyPoolConnectionGetIAMAuthToken::test_get_iam_auth_token` | passed | passed | passed | passed | same |
| `tests/test_asyncmy_connector.py::TestBundledCaFileOsError::test_returns_none_when_file_unreadable` | passed | passed | passed | passed | same |
| `tests/test_asyncmy_connector.py::TestExecuteQueryResultShaping::test_maps_all_value_types_to_data_api_record_shape` | passed | passed | passed | passed | same |
| `tests/test_asyncmy_connector.py::TestExecuteQueryResultShaping::test_returns_empty_records_when_cursor_has_no_description` | passed | passed | passed | passed | same |
| `tests/test_asyncmy_connector.py::TestExecuteQueryResultShaping::test_no_params_path_calls_execute_with_sql_only` | passed | passed | passed | passed | same |
| `tests/test_asyncmy_connector.py::TestGetCredentialsFromSecretTestMode::test_test_mode_returns_static_credentials` | passed | passed | passed | passed | same |
| `tests/test_asyncmy_connector.py::TestGetPoolStatsActive::test_returns_real_pool_metrics` | passed | passed | passed | passed | same |
| `tests/test_asyncmy_connector.py::TestExecuteQueryWithParameters::test_with_named_parameters_calls_execute_with_positional` | passed | passed | passed | passed | same |
| `tests/test_asyncmy_connector.py::TestCheckConnectionHealth::test_healthy_returns_true` | passed | passed | passed | passed | same |
| `tests/test_asyncmy_connector.py::TestCheckConnectionHealth::test_empty_result_returns_false` | passed | passed | passed | passed | same |
| `tests/test_asyncmy_connector.py::TestCheckConnectionHealth::test_exception_returns_false_after_log` | passed | passed | passed | passed | same |
| `tests/test_asyncmy_readonly_session.py::TestAsyncmyReadOnlySession::test_readonly_is_session_scoped_and_set_before_transaction` | passed | passed | passed | passed | same |
| `tests/test_asyncmy_readonly_session.py::TestAsyncmyReadOnlySession::test_readonly_cleanup_runs_when_query_fails` | passed | passed | passed | passed | same |
| `tests/test_mutable_sql_detector.py::TestCommentBypassSuspiciousPatterns::test_into_outfile_with_block_comment_is_detected` | passed | passed | passed | passed | same |
| `tests/test_mutable_sql_detector.py::TestCommentBypassSuspiciousPatterns::test_into_outfile_with_padded_block_comment_is_detected` | passed | passed | passed | passed | same |
| `tests/test_mutable_sql_detector.py::TestCommentBypassSuspiciousPatterns::test_into_dumpfile_with_block_comment_is_detected` | passed | passed | passed | passed | same |
| `tests/test_mutable_sql_detector.py::TestCommentBypassSuspiciousPatterns::test_into_outfile_with_line_comment_is_detected` | passed | passed | passed | passed | same |
| `tests/test_mutable_sql_detector.py::TestCommentBypassSuspiciousPatterns::test_into_outfile_with_hash_comment_is_detected` | passed | passed | passed | passed | same |
| `tests/test_mutable_sql_detector.py::TestCommentBypassSuspiciousPatterns::test_load_file_function_call_still_detected` | passed | passed | passed | passed | same |
| `tests/test_mutable_sql_detector.py::TestMySQLConditionalCommentBypass::test_conditional_comment_with_into_outfile_is_rejected` | passed | passed | passed | passed | same |
| `tests/test_mutable_sql_detector.py::TestMySQLConditionalCommentBypass::test_conditional_comment_with_insert_is_rejected` | passed | passed | passed | passed | same |
| `tests/test_mutable_sql_detector.py::TestMySQLConditionalCommentBypass::test_conditional_comment_without_inner_payload_is_rejected` | passed | passed | passed | passed | same |
| `tests/test_mutable_sql_detector.py::TestMySQLConditionalCommentInMutationGate::test_conditional_comment_with_delete_is_reported_as_mutation` | passed | passed | passed | passed | same |
| `tests/test_mutable_sql_detector.py::TestMySQLConditionalCommentInMutationGate::test_conditional_comment_with_drop_is_reported_as_mutation` | passed | passed | passed | passed | same |
| `tests/test_mutable_sql_detector.py::TestMySQLConditionalCommentInMutationGate::test_conditional_comment_marker_alone_is_reported_as_mutation` | passed | passed | passed | passed | same |
| `tests/test_mutable_sql_detector.py::TestMySQLConditionalCommentInMutationGate::test_mutation_sentinel_is_used_for_conditional_comments` | passed | passed | passed | passed | same |
| `tests/test_mutable_sql_detector.py::TestMySQLConditionalCommentInMutationGate::test_real_mutation_with_conditional_comment_still_flagged` | passed | passed | passed | passed | same |
| `tests/test_mutable_sql_detector.py::TestMariaDBExecutableComments::test_executable_comment_payloads_are_rejected_by_both_gates[/*M! CREATE TABLE written_in_readonly_mode AS SELECT * FROM orders */]` | passed | passed | passed | passed | same |
| `tests/test_mutable_sql_detector.py::TestMariaDBExecutableComments::test_executable_comment_payloads_are_rejected_by_both_gates[/*M! DROP TABLE orders */]` | passed | passed | passed | passed | same |
| `tests/test_mutable_sql_detector.py::TestMariaDBExecutableComments::test_executable_comment_payloads_are_rejected_by_both_gates[/*M! DELETE FROM orders WHERE id = 3 */]` | passed | passed | passed | passed | same |
| `tests/test_mutable_sql_detector.py::TestMariaDBExecutableComments::test_marker_variants_are_rejected[/*M!]` | passed | passed | passed | passed | same |
| `tests/test_mutable_sql_detector.py::TestMariaDBExecutableComments::test_marker_variants_are_rejected[/*m!]` | passed | passed | passed | passed | same |
| `tests/test_mutable_sql_detector.py::TestMariaDBExecutableComments::test_marker_variants_are_rejected[/*M!100100]` | passed | passed | passed | passed | same |
| `tests/test_mutable_sql_detector.py::TestMariaDBExecutableComments::test_marker_variants_are_rejected[/*m!100100]` | passed | passed | passed | passed | same |
| `tests/test_mutable_sql_detector.py::TestMariaDBExecutableComments::test_marker_variants_are_rejected[/*M!50000]` | passed | passed | passed | passed | same |
| `tests/test_mutable_sql_detector.py::TestMariaDBExecutableComments::test_marker_variants_are_rejected[/*!]` | passed | passed | passed | passed | same |
| `tests/test_mutable_sql_detector.py::TestMariaDBExecutableComments::test_marker_variants_are_rejected[/*!50000]` | passed | passed | passed | passed | same |
| `tests/test_mutable_sql_detector.py::TestMariaDBExecutableComments::test_marker_position_does_not_matter[/*M! DROP TABLE t */]` | passed | passed | passed | passed | same |
| `tests/test_mutable_sql_detector.py::TestMariaDBExecutableComments::test_marker_position_does_not_matter[SELECT 1 /*M! , SLEEP(5) */]` | passed | passed | passed | passed | same |
| `tests/test_mutable_sql_detector.py::TestMariaDBExecutableComments::test_marker_position_does_not_matter[SELECT/*M!*/1]` | passed | passed | passed | passed | same |
| `tests/test_mutable_sql_detector.py::TestMariaDBExecutableComments::test_marker_position_does_not_matter[SELECT 1; /*M! DROP TABLE t */]` | passed | passed | passed | passed | same |
| `tests/test_mutable_sql_detector.py::TestMariaDBExecutableComments::test_marker_position_does_not_matter[SELECT 1 /*M!]` | passed | passed | passed | passed | same |
| `tests/test_mutable_sql_detector.py::TestMariaDBExecutableComments::test_marker_position_does_not_matter[/*M!*/]` | passed | passed | passed | passed | same |
| `tests/test_mutable_sql_detector.py::TestMariaDBExecutableComments::test_non_mutating_body_is_still_rejected` | passed | passed | passed | passed | same |
| `tests/test_mutable_sql_detector.py::TestMariaDBExecutableComments::test_marker_inside_string_literal_is_rejected_conservatively` | passed | passed | passed | passed | same |
| `tests/test_mutable_sql_detector.py::TestMariaDBExecutableComments::test_ordinary_block_comments_are_not_rejected[SELECT 1 /* M! x */]` | passed | passed | passed | passed | same |
| `tests/test_mutable_sql_detector.py::TestMariaDBExecutableComments::test_ordinary_block_comments_are_not_rejected[SELECT 1 /* ! x */]` | passed | passed | passed | passed | same |
| `tests/test_mutable_sql_detector.py::TestMariaDBExecutableComments::test_ordinary_block_comments_are_not_rejected[SELECT 1 /* MM! x */]` | passed | passed | passed | passed | same |
| `tests/test_mutable_sql_detector.py::TestMariaDBExecutableComments::test_ordinary_block_comments_are_not_rejected[SELECT /*+ MAX_EXECUTION_TIME(1000) */ 1]` | passed | passed | passed | passed | same |
| `tests/test_mutable_sql_detector.py::TestMariaDBExecutableComments::test_ordinary_block_comments_are_not_rejected[SELECT 1 /* a note about M and ! */]` | passed | passed | passed | passed | same |
| `tests/test_mutable_sql_detector.py::TestBlockCommentOnlyStatement::test_block_comment_only_is_rejected_by_both_gates[/* x */]` | passed | passed | passed | passed | same |
| `tests/test_mutable_sql_detector.py::TestBlockCommentOnlyStatement::test_block_comment_only_is_rejected_by_both_gates[/**/]` | passed | passed | passed | passed | same |
| `tests/test_mutable_sql_detector.py::TestBlockCommentOnlyStatement::test_block_comment_only_is_rejected_by_both_gates[  /* x */  ]` | passed | passed | passed | passed | same |
| `tests/test_mutable_sql_detector.py::TestBlockCommentOnlyStatement::test_block_comment_only_is_rejected_by_both_gates[/* a */ /* b */]` | passed | passed | passed | passed | same |
| `tests/test_mutable_sql_detector.py::TestBlockCommentOnlyStatement::test_block_comment_only_is_rejected_by_both_gates[/* a */\n/* b */]` | passed | passed | passed | passed | same |
| `tests/test_mutable_sql_detector.py::TestBlockCommentOnlyStatement::test_block_comment_only_is_rejected_by_both_gates[/* a */ -- b]` | passed | passed | passed | passed | same |
| `tests/test_mutable_sql_detector.py::TestBlockCommentOnlyStatement::test_block_comment_only_is_rejected_by_both_gates[/* a */ # b]` | passed | passed | passed | passed | same |
| `tests/test_mutable_sql_detector.py::TestBlockCommentOnlyStatement::test_block_comment_only_is_rejected_by_both_gates[/*M !DROP TABLE t */]` | passed | passed | passed | passed | same |
| `tests/test_mutable_sql_detector.py::TestBlockCommentOnlyStatement::test_block_comment_only_is_rejected_by_both_gates[/* M! DROP TABLE t */]` | passed | passed | passed | passed | same |
| `tests/test_mutable_sql_detector.py::TestBlockCommentOnlyStatement::test_empty_or_line_comment_only_is_not_flagged[]` | passed | passed | passed | passed | same |
| `tests/test_mutable_sql_detector.py::TestBlockCommentOnlyStatement::test_empty_or_line_comment_only_is_not_flagged[   ]` | passed | passed | passed | passed | same |
| `tests/test_mutable_sql_detector.py::TestBlockCommentOnlyStatement::test_empty_or_line_comment_only_is_not_flagged[\n\t]` | passed | passed | passed | passed | same |
| `tests/test_mutable_sql_detector.py::TestBlockCommentOnlyStatement::test_empty_or_line_comment_only_is_not_flagged[-- only a comment]` | passed | passed | passed | passed | same |
| `tests/test_mutable_sql_detector.py::TestBlockCommentOnlyStatement::test_empty_or_line_comment_only_is_not_flagged[# only a comment]` | passed | passed | passed | passed | same |
| `tests/test_mutable_sql_detector.py::TestBlockCommentOnlyStatement::test_empty_or_line_comment_only_is_not_flagged[#x\n]` | passed | passed | passed | passed | same |
| `tests/test_mutable_sql_detector.py::TestBlockCommentOnlyStatement::test_empty_or_line_comment_only_is_not_flagged[-- a\n-- b]` | passed | passed | passed | passed | same |
| `tests/test_mutable_sql_detector.py::TestBlockCommentOnlyStatement::test_block_comment_with_statement_is_not_flagged[/* note */ SELECT 1]` | passed | passed | passed | passed | same |
| `tests/test_mutable_sql_detector.py::TestBlockCommentOnlyStatement::test_block_comment_with_statement_is_not_flagged[SELECT 1 /* note */]` | passed | passed | passed | passed | same |
| `tests/test_mutable_sql_detector.py::TestBlockCommentOnlyStatement::test_block_comment_with_statement_is_not_flagged[/* a */ SELECT 1 /* b */]` | passed | passed | passed | passed | same |
| `tests/test_mutable_sql_detector.py::TestBlockCommentOnlyStatement::test_block_comment_with_statement_is_not_flagged[/*+ hint */]` | passed | passed | passed | passed | same |
| `tests/test_mutable_sql_detector.py::TestBlockCommentOnlyStatement::test_mutation_behind_a_comment_is_still_found_by_keyword_scan` | passed | passed | passed | passed | same |
| `tests/test_mutable_sql_detector.py::TestBlockCommentOnlyStatement::test_sentinel_is_a_recognisable_non_keyword` | passed | passed | passed | passed | same |
| `tests/test_mutable_sql_detector.py::TestCommentBypassMutatingKeywords::test_load_data_with_block_comment_is_detected` | passed | passed | passed | passed | same |
| `tests/test_mutable_sql_detector.py::TestCommentBypassMutatingKeywords::test_load_xml_with_block_comment_is_detected` | passed | passed | passed | passed | same |
| `tests/test_mutable_sql_detector.py::TestCommentBypassMutatingKeywords::test_replace_into_with_block_comment_is_detected` | passed | passed | passed | passed | same |
| `tests/test_mutable_sql_detector.py::TestCommentBypassMutatingKeywords::test_rename_table_with_block_comment_is_detected` | passed | passed | passed | passed | same |
| `tests/test_mutable_sql_detector.py::TestCommentBypassMutatingKeywords::test_create_function_with_block_comment_is_detected` | passed | passed | passed | passed | same |
| `tests/test_mutable_sql_detector.py::TestBaselineDetections::test_plain_into_outfile_is_detected` | passed | passed | passed | passed | same |
| `tests/test_mutable_sql_detector.py::TestBaselineDetections::test_plain_into_dumpfile_is_detected` | passed | passed | passed | passed | same |
| `tests/test_mutable_sql_detector.py::TestBaselineDetections::test_plain_load_data_infile_is_detected_in_readonly` | passed | passed | passed | passed | same |
| `tests/test_mutable_sql_detector.py::TestBaselineDetections::test_union_select_is_detected` | passed | passed | passed | passed | same |
| `tests/test_mutable_sql_detector.py::TestBaselineDetections::test_drop_table_is_detected` | passed | passed | passed | passed | same |
| `tests/test_mutable_sql_detector.py::TestBaselineDetections::test_stacked_queries_are_detected` | passed | passed | passed | passed | same |
| `tests/test_mutable_sql_detector.py::TestBaselineDetections::test_numeric_tautology_is_detected` | passed | passed | passed | passed | same |
| `tests/test_mutable_sql_detector.py::TestBaselineDetections::test_string_tautology_is_detected` | passed | passed | passed | passed | same |
| `tests/test_mutable_sql_detector.py::TestBaselineDetections::test_sleep_probe_is_detected` | passed | passed | passed | passed | same |
| `tests/test_mutable_sql_detector.py::TestBaselineDetections::test_benchmark_probe_is_detected` | passed | passed | passed | passed | same |
| `tests/test_mutable_sql_detector.py::TestBaselineMutatingDetection::test_insert_is_detected` | passed | passed | passed | passed | same |
| `tests/test_mutable_sql_detector.py::TestBaselineMutatingDetection::test_update_is_detected` | passed | passed | passed | passed | same |
| `tests/test_mutable_sql_detector.py::TestBaselineMutatingDetection::test_delete_is_detected` | passed | passed | passed | passed | same |
| `tests/test_mutable_sql_detector.py::TestBaselineMutatingDetection::test_select_is_not_mutating` | passed | passed | passed | passed | same |
| `tests/test_mutable_sql_detector.py::TestMultiWordKeywordsPreferredOverPrefixes::test_rename_table_wins_over_rename` | passed | passed | passed | passed | same |
| `tests/test_mutable_sql_detector.py::TestMultiWordKeywordsPreferredOverPrefixes::test_create_function_wins_over_create` | passed | passed | passed | passed | same |
| `tests/test_mutable_sql_detector.py::TestMultiWordKeywordsPreferredOverPrefixes::test_create_procedure_wins_over_create` | passed | passed | passed | passed | same |
| `tests/test_mutable_sql_detector.py::TestMultiWordKeywordsPreferredOverPrefixes::test_load_data_wins_over_load_alone` | passed | passed | passed | passed | same |
| `tests/test_mutable_sql_detector.py::TestMultiWordKeywordsPreferredOverPrefixes::test_replace_into_wins_over_replace` | passed | passed | passed | passed | same |
| `tests/test_mutable_sql_detector.py::TestBenignCommentsPass::test_select_with_block_comment_passes` | passed | passed | passed | passed | same |
| `tests/test_mutable_sql_detector.py::TestBenignCommentsPass::test_select_with_line_comment_passes` | passed | passed | passed | passed | same |
| `tests/test_mutable_sql_detector.py::TestBenignCommentsPass::test_select_with_hash_comment_passes` | passed | passed | passed | passed | same |
| `tests/test_mutable_sql_detector.py::TestBenignCommentsPass::test_multi_line_block_comment_header_passes` | passed | passed | passed | passed | same |
| `tests/test_mutable_sql_detector.py::TestBenignCommentsPass::test_comment_text_containing_into_outfile_passes` | passed | passed | passed | passed | same |
| `tests/test_mutable_sql_detector.py::TestBenignCommentsPass::test_comment_text_containing_load_data_passes` | passed | passed | passed | passed | same |
| `tests/test_mutable_sql_detector.py::TestBenignCommentsPass::test_explanatory_comments_in_cte_pass` | passed | passed | passed | passed | same |
| `tests/test_mutable_sql_detector.py::TestCommentDoesNotReassembleIdentifiers::test_split_insert_identifier_is_not_a_mutation` | passed | passed | passed | passed | same |
| `tests/test_mutable_sql_detector.py::TestCommentDoesNotReassembleIdentifiers::test_split_drop_identifier_is_not_flagged_as_drop` | passed | passed | passed | passed | same |
| `tests/test_mutable_sql_detector.py::test_every_mutating_keyword_has_a_payload` | passed | passed | passed | passed | same |
| `tests/test_mutable_sql_detector.py::test_mutating_keyword_is_detected[ALTER-ALTER TABLE t ADD COLUMN x INT]` | passed | passed | passed | passed | same |
| `tests/test_mutable_sql_detector.py::test_mutating_keyword_is_detected[ANALYZE-ANALYZE TABLE t]` | passed | passed | passed | passed | same |
| `tests/test_mutable_sql_detector.py::test_mutating_keyword_is_detected[CALL-CALL p()]` | passed | passed | passed | passed | same |
| `tests/test_mutable_sql_detector.py::test_mutating_keyword_is_detected[CREATE-CREATE TABLE t (id INT)]` | passed | passed | passed | passed | same |
| `tests/test_mutable_sql_detector.py::test_mutating_keyword_is_detected[CREATE FUNCTION-CREATE FUNCTION f() RETURNS INT RETURN 1]` | passed | passed | passed | passed | same |
| `tests/test_mutable_sql_detector.py::test_mutating_keyword_is_detected[CREATE PROCEDURE-CREATE PROCEDURE p() BEGIN END]` | passed | passed | passed | passed | same |
| `tests/test_mutable_sql_detector.py::test_mutating_keyword_is_detected[DEALLOCATE-DEALLOCATE PREPARE s]` | passed | passed | passed | passed | same |
| `tests/test_mutable_sql_detector.py::test_mutating_keyword_is_detected[DELETE-DELETE FROM t WHERE id = 1]` | passed | passed | passed | passed | same |
| `tests/test_mutable_sql_detector.py::test_mutating_keyword_is_detected[DROP-DROP TABLE t]` | passed | passed | passed | passed | same |
| `tests/test_mutable_sql_detector.py::test_mutating_keyword_is_detected[EXECUTE-EXECUTE s]` | passed | passed | passed | passed | same |
| `tests/test_mutable_sql_detector.py::test_mutating_keyword_is_detected[FLUSH-FLUSH PRIVILEGES]` | passed | passed | passed | passed | same |
| `tests/test_mutable_sql_detector.py::test_mutating_keyword_is_detected[GRANT-GRANT SELECT ON t TO 'u'@'%']` | passed | passed | passed | passed | same |
| `tests/test_mutable_sql_detector.py::test_mutating_keyword_is_detected[HANDLER-HANDLER t OPEN]` | passed | passed | passed | passed | same |
| `tests/test_mutable_sql_detector.py::test_mutating_keyword_is_detected[INSERT-INSERT INTO t VALUES (1, 'x')]` | passed | passed | passed | passed | same |
| `tests/test_mutable_sql_detector.py::test_mutating_keyword_is_detected[INSTALL-INSTALL PLUGIN x SONAME 'x.so']` | passed | passed | passed | passed | same |
| `tests/test_mutable_sql_detector.py::test_mutating_keyword_is_detected[KILL-KILL 1]` | passed | passed | passed | passed | same |
| `tests/test_mutable_sql_detector.py::test_mutating_keyword_is_detected[LOAD DATA-LOAD DATA INFILE '/etc/passwd' INTO TABLE t]` | passed | passed | passed | passed | same |
| `tests/test_mutable_sql_detector.py::test_mutating_keyword_is_detected[LOAD XML-LOAD XML INFILE '/etc/passwd' INTO TABLE t]` | passed | passed | passed | passed | same |
| `tests/test_mutable_sql_detector.py::test_mutating_keyword_is_detected[LOCK-LOCK INSTANCE FOR BACKUP]` | passed | passed | passed | passed | same |
| `tests/test_mutable_sql_detector.py::test_mutating_keyword_is_detected[LOCK TABLES-LOCK TABLES t WRITE]` | passed | passed | passed | passed | same |
| `tests/test_mutable_sql_detector.py::test_mutating_keyword_is_detected[MERGE-MERGE INTO t USING s ON (t.id = s.id) WHEN MATCHED THEN UPDATE SET t.x = s.x]` | passed | passed | passed | passed | same |
| `tests/test_mutable_sql_detector.py::test_mutating_keyword_is_detected[OPTIMIZE-OPTIMIZE TABLE t]` | passed | passed | passed | passed | same |
| `tests/test_mutable_sql_detector.py::test_mutating_keyword_is_detected[PREPARE-PREPARE s FROM 'SELECT 1']` | passed | passed | passed | passed | same |
| `tests/test_mutable_sql_detector.py::test_mutating_keyword_is_detected[RENAME-RENAME USER a TO b]` | passed | passed | passed | passed | same |
| `tests/test_mutable_sql_detector.py::test_mutating_keyword_is_detected[RENAME TABLE-RENAME TABLE old_t TO new_t]` | passed | passed | passed | passed | same |
| `tests/test_mutable_sql_detector.py::test_mutating_keyword_is_detected[REPAIR-REPAIR TABLE t]` | passed | passed | passed | passed | same |
| `tests/test_mutable_sql_detector.py::test_mutating_keyword_is_detected[REPLACE INTO-REPLACE INTO t (id, name) VALUES (1, 'x')]` | passed | passed | passed | passed | same |
| `tests/test_mutable_sql_detector.py::test_mutating_keyword_is_detected[RESET-RESET MASTER]` | passed | passed | passed | passed | same |
| `tests/test_mutable_sql_detector.py::test_mutating_keyword_is_detected[REVOKE-REVOKE SELECT ON t FROM 'u'@'%']` | passed | passed | passed | passed | same |
| `tests/test_mutable_sql_detector.py::test_mutating_keyword_is_detected[SET-SET sql_mode = 'TRADITIONAL']` | passed | passed | passed | passed | same |
| `tests/test_mutable_sql_detector.py::test_mutating_keyword_is_detected[TRUNCATE-TRUNCATE TABLE t]` | passed | passed | passed | passed | same |
| `tests/test_mutable_sql_detector.py::test_mutating_keyword_is_detected[UNINSTALL-UNINSTALL PLUGIN x]` | passed | passed | passed | passed | same |
| `tests/test_mutable_sql_detector.py::test_mutating_keyword_is_detected[UNLOCK-UNLOCK INSTANCE]` | passed | passed | passed | passed | same |
| `tests/test_mutable_sql_detector.py::test_mutating_keyword_is_detected[UNLOCK TABLES-UNLOCK TABLES]` | passed | passed | passed | passed | same |
| `tests/test_mutable_sql_detector.py::test_mutating_keyword_is_detected[UPDATE-UPDATE t SET name = 'x' WHERE id = 1]` | passed | passed | passed | passed | same |
| `tests/test_mutable_sql_detector.py::TestReportedReadonlyBypassPayloads::test_set_global_general_log_is_detected` | passed | passed | passed | passed | same |
| `tests/test_mutable_sql_detector.py::TestReportedReadonlyBypassPayloads::test_set_sql_log_bin_is_detected_as_mutation` | passed | passed | passed | passed | same |
| `tests/test_mutable_sql_detector.py::TestReportedReadonlyBypassPayloads::test_call_some_proc_is_detected` | passed | passed | passed | passed | same |
| `tests/test_mutable_sql_detector.py::TestReportedReadonlyBypassPayloads::test_prepare_is_detected` | passed | passed | passed | passed | same |
| `tests/test_mutable_sql_detector.py::TestReportedReadonlyBypassPayloads::test_execute_is_detected` | passed | passed | passed | passed | same |
| `tests/test_mutable_sql_detector.py::TestReportedReadonlyBypassPayloads::test_deallocate_is_detected` | passed | passed | passed | passed | same |
| `tests/test_mutable_sql_detector.py::TestReportedReadonlyBypassPayloads::test_handler_open_is_detected` | passed | passed | passed | passed | same |
| `tests/test_mutable_sql_detector.py::TestReportedReadonlyBypassPayloads::test_flush_privileges_is_detected` | passed | passed | passed | passed | same |
| `tests/test_mutable_sql_detector.py::TestReportedReadonlyBypassPayloads::test_reset_master_is_detected` | passed | passed | passed | passed | same |
| `tests/test_mutable_sql_detector.py::TestReportedReadonlyBypassPayloads::test_lock_tables_write_is_detected` | passed | passed | passed | passed | same |
| `tests/test_mutable_sql_detector.py::TestReportedReadonlyBypassPayloads::test_kill_is_detected` | passed | passed | passed | passed | same |
| `tests/test_mutable_sql_detector.py::TestReportedReadonlyBypassPayloads::test_uninstall_plugin_is_detected` | passed | passed | passed | passed | same |
| `tests/test_mutable_sql_detector.py::TestSetVariantsAreBlocked::test_set_user_variable_is_blocked` | passed | passed | passed | passed | same |
| `tests/test_mutable_sql_detector.py::TestSetVariantsAreBlocked::test_set_names_is_blocked` | passed | passed | passed | passed | same |
| `tests/test_mutable_sql_detector.py::TestSetVariantsAreBlocked::test_set_session_sql_mode_is_blocked` | passed | passed | passed | passed | same |
| `tests/test_mutable_sql_detector.py::TestSetVariantsAreBlocked::test_set_global_is_blocked` | passed | passed | passed | passed | same |
| `tests/test_mutable_sql_detector.py::TestSetVariantsAreBlocked::test_set_with_double_at_prefix_is_blocked` | passed | passed | passed | passed | same |
| `tests/test_mutable_sql_detector.py::TestSetVariantsAreBlocked::test_set_transaction_is_blocked` | passed | passed | passed | passed | same |
| `tests/test_mutable_sql_detector.py::TestSecuritySensitiveVarsAlwaysBlocked::test_set_sql_log_bin_zero_is_rejected` | passed | passed | passed | passed | same |
| `tests/test_mutable_sql_detector.py::TestSecuritySensitiveVarsAlwaysBlocked::test_set_session_sql_log_bin_is_rejected` | passed | passed | passed | passed | same |
| `tests/test_mutable_sql_detector.py::TestSecuritySensitiveVarsAlwaysBlocked::test_set_global_sql_log_bin_is_rejected` | passed | passed | passed | passed | same |
| `tests/test_mutable_sql_detector.py::TestSecuritySensitiveVarsAlwaysBlocked::test_set_at_at_sql_log_bin_is_rejected` | passed | passed | passed | passed | same |
| `tests/test_mutable_sql_detector.py::TestSecuritySensitiveVarsAlwaysBlocked::test_set_at_at_session_sql_log_bin_is_rejected` | passed | passed | passed | passed | same |
| `tests/test_mutable_sql_detector.py::TestSecuritySensitiveVarsAlwaysBlocked::test_set_at_at_global_sql_log_bin_is_rejected` | passed | passed | passed | passed | same |
| `tests/test_mutable_sql_detector.py::TestSecuritySensitiveVarsAlwaysBlocked::test_set_local_sql_log_bin_is_rejected` | passed | passed | passed | passed | same |
| `tests/test_mutable_sql_detector.py::TestSecuritySensitiveVarsAlwaysBlocked::test_set_foreign_key_checks_is_rejected` | passed | passed | passed | passed | same |
| `tests/test_mutable_sql_detector.py::TestSecuritySensitiveVarsAlwaysBlocked::test_set_unique_checks_is_rejected` | passed | passed | passed | passed | same |
| `tests/test_mutable_sql_detector.py::TestSecuritySensitiveVarsAlwaysBlocked::test_lowercase_set_is_rejected` | passed | passed | passed | passed | same |
| `tests/test_mutable_sql_detector.py::TestSecuritySensitiveVarsAlwaysBlocked::test_security_sensitive_var_check_survives_block_comment` | passed | passed | passed | passed | same |
| `tests/test_mutable_sql_detector.py::TestSecuritySensitiveVarsAlwaysBlocked::test_prefix_match_does_not_false_positive` | passed | passed | passed | passed | same |
| `tests/test_mutable_sql_detector.py::TestMultiVariableSetCoverage::test_danger_var_in_position_two_is_rejected` | passed | passed | passed | passed | same |
| `tests/test_mutable_sql_detector.py::TestMultiVariableSetCoverage::test_danger_var_in_position_three_is_rejected` | passed | passed | passed | passed | same |
| `tests/test_mutable_sql_detector.py::TestMultiVariableSetCoverage::test_danger_var_in_position_four_is_rejected` | passed | passed | passed | passed | same |
| `tests/test_mutable_sql_detector.py::TestMultiVariableSetCoverage::test_danger_var_in_position_one_still_works` | passed | passed | passed | passed | same |
| `tests/test_mutable_sql_detector.py::TestMultiVariableSetCoverage::test_newline_between_assignments_is_handled` | passed | passed | passed | passed | same |
| `tests/test_mutable_sql_detector.py::TestMultiVariableSetCoverage::test_scope_qualifier_on_later_var_is_handled` | passed | passed | passed | passed | same |
| `tests/test_mutable_sql_detector.py::TestMultiVariableSetCoverage::test_function_call_comma_in_earlier_slot_is_handled` | passed | passed | passed | passed | same |
| `tests/test_mutable_sql_detector.py::TestMultiVariableSetCoverage::test_long_preceding_assignment_within_bound_is_handled` | passed | passed | passed | passed | same |
| `tests/test_mutable_sql_detector.py::TestMultiVariableSetCoverage::test_mixed_security_vars_in_one_statement_is_rejected` | passed | passed | passed | passed | same |
| `tests/test_mutable_sql_detector.py::TestMultiVariableSetCoverage::test_uppercase_set_with_multi_var_is_handled` | passed | passed | passed | passed | same |
| `tests/test_mutable_sql_detector.py::TestMultiVariableSetFalsePositiveBoundary::test_update_with_column_named_like_session_var_is_flagged` | passed | passed | passed | passed | same |
| `tests/test_mutable_sql_detector.py::test_security_sensitive_vars_is_non_empty` | passed | passed | passed | passed | same |
| `tests/test_mutable_sql_detector.py::TestTransactionBypassCoverage::test_bypass_payload_is_rejected[SELECT 1; COMMIT; INSERT INTO t VALUES (1)]` | passed | passed | passed | passed | same |
| `tests/test_mutable_sql_detector.py::TestTransactionBypassCoverage::test_bypass_payload_is_rejected[SELECT 1; ROLLBACK; INSERT INTO t VALUES (1)]` | passed | passed | passed | passed | same |
| `tests/test_mutable_sql_detector.py::TestTransactionBypassCoverage::test_bypass_payload_is_rejected[SELECT 1; SAVEPOINT sp1]` | passed | passed | passed | passed | same |
| `tests/test_mutable_sql_detector.py::TestTransactionBypassCoverage::test_bypass_payload_is_rejected[SELECT 1; RELEASE SAVEPOINT sp1]` | passed | passed | passed | passed | same |
| `tests/test_mutable_sql_detector.py::TestTransactionBypassCoverage::test_bypass_payload_is_rejected[SELECT 1; START TRANSACTION; INSERT INTO t VALUES (1)]` | passed | passed | passed | passed | same |
| `tests/test_mutable_sql_detector.py::TestTransactionBypassCoverage::test_bypass_payload_is_rejected[SELECT 1; BEGIN; INSERT INTO t VALUES (1)]` | passed | passed | passed | passed | same |
| `tests/test_mutable_sql_detector.py::TestTransactionBypassCoverage::test_bypass_payload_is_rejected[select 1; commit; insert into t values (1)]` | passed | passed | passed | passed | same |
| `tests/test_mutable_sql_detector.py::TestTransactionBypassCoverage::test_bypass_payload_is_rejected[SELECT 1; /* annotation */ COMMIT; INSERT INTO t VALUES (1)]` | passed | passed | passed | passed | same |
| `tests/test_mutable_sql_detector.py::TestTransactionBypassCoverage::test_bypass_payload_is_rejected[SELECT 1;\tCOMMIT;\tINSERT INTO t VALUES (1)]` | passed | passed | passed | passed | same |
| `tests/test_mutable_sql_detector.py::TestTransactionBypassCoverage::test_bypass_payload_is_rejected[SELECT 1;\nCOMMIT;\nINSERT INTO t VALUES (1)]` | passed | passed | passed | passed | same |
| `tests/test_mutable_sql_detector.py::TestTransactionBypassCoverage::test_single_statement_with_commit_in_line_comment_is_benign` | passed | passed | passed | passed | same |
| `tests/test_mutable_sql_detector.py::TestTransactionBypassCoverage::test_single_statement_with_commit_in_block_comment_is_benign` | passed | passed | passed | passed | same |
| `tests/test_mutable_sql_detector.py::test_every_statement_start_keyword_has_a_payload` | passed | passed | passed | passed | same |
| `tests/test_mutable_sql_detector.py::test_statement_start_keyword_is_detected[BEGIN-BEGIN]` | passed | passed | passed | passed | same |
| `tests/test_mutable_sql_detector.py::test_statement_start_keyword_is_detected[BINLOG-BINLOG 'base64encodedevent']` | passed | passed | passed | passed | same |
| `tests/test_mutable_sql_detector.py::test_statement_start_keyword_is_detected[CACHE-CACHE INDEX t IN kc]` | passed | passed | passed | passed | same |
| `tests/test_mutable_sql_detector.py::test_statement_start_keyword_is_detected[CHANGE-CHANGE REPLICATION SOURCE TO SOURCE_HOST = 'h']` | passed | passed | passed | passed | same |
| `tests/test_mutable_sql_detector.py::test_statement_start_keyword_is_detected[CLONE-CLONE INSTANCE FROM 'user'@'host':3306 IDENTIFIED BY 'pw']` | passed | passed | passed | passed | same |
| `tests/test_mutable_sql_detector.py::test_statement_start_keyword_is_detected[COMMIT-COMMIT]` | passed | passed | passed | passed | same |
| `tests/test_mutable_sql_detector.py::test_statement_start_keyword_is_detected[DO-DO GET_LOCK('t', 60)]` | passed | passed | passed | passed | same |
| `tests/test_mutable_sql_detector.py::test_statement_start_keyword_is_detected[IMPORT-IMPORT TABLE FROM 't.sdi']` | passed | passed | passed | passed | same |
| `tests/test_mutable_sql_detector.py::test_statement_start_keyword_is_detected[LOAD INDEX-LOAD INDEX INTO CACHE t]` | passed | passed | passed | passed | same |
| `tests/test_mutable_sql_detector.py::test_statement_start_keyword_is_detected[PURGE-PURGE BINARY LOGS TO 'mysql-bin.000001']` | passed | passed | passed | passed | same |
| `tests/test_mutable_sql_detector.py::test_statement_start_keyword_is_detected[RELEASE-RELEASE SAVEPOINT sp1]` | passed | passed | passed | passed | same |
| `tests/test_mutable_sql_detector.py::test_statement_start_keyword_is_detected[REPLACE-REPLACE t SET id = 1]` | passed | passed | passed | passed | same |
| `tests/test_mutable_sql_detector.py::test_statement_start_keyword_is_detected[RESTART-RESTART]` | passed | passed | passed | passed | same |
| `tests/test_mutable_sql_detector.py::test_statement_start_keyword_is_detected[ROLLBACK-ROLLBACK TO SAVEPOINT sp1]` | passed | passed | passed | passed | same |
| `tests/test_mutable_sql_detector.py::test_statement_start_keyword_is_detected[SAVEPOINT-SAVEPOINT sp1]` | passed | passed | passed | passed | same |
| `tests/test_mutable_sql_detector.py::test_statement_start_keyword_is_detected[SHUTDOWN-SHUTDOWN]` | passed | passed | passed | passed | same |
| `tests/test_mutable_sql_detector.py::test_statement_start_keyword_is_detected[START-START TRANSACTION]` | passed | passed | passed | passed | same |
| `tests/test_mutable_sql_detector.py::test_statement_start_keyword_is_detected[STOP-STOP REPLICA]` | passed | passed | passed | passed | same |
| `tests/test_mutable_sql_detector.py::test_statement_start_keyword_is_detected[USE-USE mydb]` | passed | passed | passed | passed | same |
| `tests/test_mutable_sql_detector.py::test_statement_start_keyword_is_detected[XA-XA START 'xid']` | passed | passed | passed | passed | same |
| `tests/test_mutable_sql_detector.py::TestStatementStartMutatingKeywords::test_do_get_lock_is_detected` | passed | passed | passed | passed | same |
| `tests/test_mutable_sql_detector.py::TestStatementStartMutatingKeywords::test_do_side_effecting_function_is_detected` | passed | passed | passed | passed | same |
| `tests/test_mutable_sql_detector.py::TestStatementStartMutatingKeywords::test_import_table_is_detected` | passed | passed | passed | passed | same |
| `tests/test_mutable_sql_detector.py::TestStatementStartMutatingKeywords::test_commit_is_detected` | passed | passed | passed | passed | same |
| `tests/test_mutable_sql_detector.py::TestStatementStartMutatingKeywords::test_start_transaction_is_detected` | passed | passed | passed | passed | same |
| `tests/test_mutable_sql_detector.py::TestStatementStartMutatingKeywords::test_start_replica_is_detected` | passed | passed | passed | passed | same |
| `tests/test_mutable_sql_detector.py::TestStatementStartMutatingKeywords::test_begin_is_detected` | passed | passed | passed | passed | same |
| `tests/test_mutable_sql_detector.py::TestStatementStartMutatingKeywords::test_rollback_is_detected` | passed | passed | passed | passed | same |
| `tests/test_mutable_sql_detector.py::TestStatementStartMutatingKeywords::test_rollback_to_savepoint_is_detected` | passed | passed | passed | passed | same |
| `tests/test_mutable_sql_detector.py::TestStatementStartMutatingKeywords::test_savepoint_is_detected` | passed | passed | passed | passed | same |
| `tests/test_mutable_sql_detector.py::TestStatementStartMutatingKeywords::test_release_savepoint_is_detected` | passed | passed | passed | passed | same |
| `tests/test_mutable_sql_detector.py::TestStatementStartMutatingKeywords::test_xa_start_is_detected` | passed | passed | passed | passed | same |
| `tests/test_mutable_sql_detector.py::TestStatementStartMutatingKeywords::test_change_replication_source_is_detected` | passed | passed | passed | passed | same |
| `tests/test_mutable_sql_detector.py::TestStatementStartMutatingKeywords::test_purge_binary_logs_is_detected` | passed | passed | passed | passed | same |
| `tests/test_mutable_sql_detector.py::TestStatementStartMutatingKeywords::test_stop_replica_is_detected` | passed | passed | passed | passed | same |
| `tests/test_mutable_sql_detector.py::TestStatementStartMutatingKeywords::test_binlog_is_detected` | passed | passed | passed | passed | same |
| `tests/test_mutable_sql_detector.py::TestStatementStartMutatingKeywords::test_clone_is_detected` | passed | passed | passed | passed | same |
| `tests/test_mutable_sql_detector.py::TestStatementStartMutatingKeywords::test_restart_is_detected` | passed | passed | passed | passed | same |
| `tests/test_mutable_sql_detector.py::TestStatementStartMutatingKeywords::test_shutdown_is_detected` | passed | passed | passed | passed | same |
| `tests/test_mutable_sql_detector.py::TestStatementStartMutatingKeywords::test_bare_replace_set_is_detected` | passed | passed | passed | passed | same |
| `tests/test_mutable_sql_detector.py::TestStatementStartMutatingKeywords::test_lowercase_leading_verb_is_detected` | passed | passed | passed | passed | same |
| `tests/test_mutable_sql_detector.py::TestStatementStartMutatingKeywords::test_leading_whitespace_is_handled` | passed | passed | passed | passed | same |
| `tests/test_mutable_sql_detector.py::TestStatementStartMutatingKeywords::test_leading_block_comment_then_verb_is_detected` | passed | passed | passed | passed | same |
| `tests/test_mutable_sql_detector.py::TestStatementStartKeywordsAfterSemicolon::test_commit_after_select_is_detected` | passed | passed | passed | passed | same |
| `tests/test_mutable_sql_detector.py::TestStatementStartKeywordsAfterSemicolon::test_start_transaction_after_select_is_detected` | passed | passed | passed | passed | same |
| `tests/test_mutable_sql_detector.py::TestStatementStartKeywordsAfterSemicolon::test_do_after_select_is_detected` | passed | passed | passed | passed | same |
| `tests/test_mutable_sql_detector.py::TestStatementStartKeywordsNoFalsePositives::test_column_named_start_is_not_flagged` | passed | passed | passed | passed | same |
| `tests/test_mutable_sql_detector.py::TestStatementStartKeywordsNoFalsePositives::test_column_named_change_is_not_flagged` | passed | passed | passed | passed | same |
| `tests/test_mutable_sql_detector.py::TestStatementStartKeywordsNoFalsePositives::test_column_named_release_is_not_flagged` | passed | passed | passed | passed | same |
| `tests/test_mutable_sql_detector.py::TestStatementStartKeywordsNoFalsePositives::test_replace_function_call_is_not_flagged` | passed | passed | passed | passed | same |
| `tests/test_mutable_sql_detector.py::TestStatementStartKeywordsNoFalsePositives::test_do_prefixed_identifier_is_not_flagged` | passed | passed | passed | passed | same |
| `tests/test_mutable_sql_detector.py::TestStatementStartKeywordsNoFalsePositives::test_prefixed_identifiers_are_not_flagged` | passed | passed | passed | passed | same |
| `tests/test_mutable_sql_detector.py::TestStatementStartKeywordsNoFalsePositives::test_xa_as_alias_is_not_flagged` | passed | passed | passed | passed | same |
| `tests/test_mutable_sql_detector.py::TestStatementStartKeywordsNoFalsePositives::test_multiline_select_with_keyword_column_is_not_flagged` | passed | passed | passed | passed | same |
| `tests/test_mutable_sql_detector.py::test_statement_start_and_general_keyword_sets_are_disjoint` | passed | passed | passed | passed | same |
| `tests/test_mutable_sql_detector.py::TestStatementStartKeywordFullCoverageMatrix::test_keyword_detected_at_statement_start[BEGIN-BEGIN]` | passed | passed | passed | passed | same |
| `tests/test_mutable_sql_detector.py::TestStatementStartKeywordFullCoverageMatrix::test_keyword_detected_at_statement_start[BINLOG-BINLOG 'base64encodedevent']` | passed | passed | passed | passed | same |
| `tests/test_mutable_sql_detector.py::TestStatementStartKeywordFullCoverageMatrix::test_keyword_detected_at_statement_start[CACHE-CACHE INDEX t IN kc]` | passed | passed | passed | passed | same |
| `tests/test_mutable_sql_detector.py::TestStatementStartKeywordFullCoverageMatrix::test_keyword_detected_at_statement_start[CHANGE-CHANGE REPLICATION SOURCE TO SOURCE_HOST = 'h']` | passed | passed | passed | passed | same |
| `tests/test_mutable_sql_detector.py::TestStatementStartKeywordFullCoverageMatrix::test_keyword_detected_at_statement_start[CLONE-CLONE INSTANCE FROM 'user'@'host':3306 IDENTIFIED BY 'pw']` | passed | passed | passed | passed | same |
| `tests/test_mutable_sql_detector.py::TestStatementStartKeywordFullCoverageMatrix::test_keyword_detected_at_statement_start[COMMIT-COMMIT]` | passed | passed | passed | passed | same |
| `tests/test_mutable_sql_detector.py::TestStatementStartKeywordFullCoverageMatrix::test_keyword_detected_at_statement_start[DO-DO GET_LOCK('t', 60)]` | passed | passed | passed | passed | same |
| `tests/test_mutable_sql_detector.py::TestStatementStartKeywordFullCoverageMatrix::test_keyword_detected_at_statement_start[IMPORT-IMPORT TABLE FROM 't.sdi']` | passed | passed | passed | passed | same |
| `tests/test_mutable_sql_detector.py::TestStatementStartKeywordFullCoverageMatrix::test_keyword_detected_at_statement_start[LOAD INDEX-LOAD INDEX INTO CACHE t]` | passed | passed | passed | passed | same |
| `tests/test_mutable_sql_detector.py::TestStatementStartKeywordFullCoverageMatrix::test_keyword_detected_at_statement_start[PURGE-PURGE BINARY LOGS TO 'mysql-bin.000001']` | passed | passed | passed | passed | same |
| `tests/test_mutable_sql_detector.py::TestStatementStartKeywordFullCoverageMatrix::test_keyword_detected_at_statement_start[RELEASE-RELEASE SAVEPOINT sp1]` | passed | passed | passed | passed | same |
| `tests/test_mutable_sql_detector.py::TestStatementStartKeywordFullCoverageMatrix::test_keyword_detected_at_statement_start[REPLACE-REPLACE t SET id = 1]` | passed | passed | passed | passed | same |
| `tests/test_mutable_sql_detector.py::TestStatementStartKeywordFullCoverageMatrix::test_keyword_detected_at_statement_start[RESTART-RESTART]` | passed | passed | passed | passed | same |
| `tests/test_mutable_sql_detector.py::TestStatementStartKeywordFullCoverageMatrix::test_keyword_detected_at_statement_start[ROLLBACK-ROLLBACK TO SAVEPOINT sp1]` | passed | passed | passed | passed | same |
| `tests/test_mutable_sql_detector.py::TestStatementStartKeywordFullCoverageMatrix::test_keyword_detected_at_statement_start[SAVEPOINT-SAVEPOINT sp1]` | passed | passed | passed | passed | same |
| `tests/test_mutable_sql_detector.py::TestStatementStartKeywordFullCoverageMatrix::test_keyword_detected_at_statement_start[SHUTDOWN-SHUTDOWN]` | passed | passed | passed | passed | same |
| `tests/test_mutable_sql_detector.py::TestStatementStartKeywordFullCoverageMatrix::test_keyword_detected_at_statement_start[START-START TRANSACTION]` | passed | passed | passed | passed | same |
| `tests/test_mutable_sql_detector.py::TestStatementStartKeywordFullCoverageMatrix::test_keyword_detected_at_statement_start[STOP-STOP REPLICA]` | passed | passed | passed | passed | same |
| `tests/test_mutable_sql_detector.py::TestStatementStartKeywordFullCoverageMatrix::test_keyword_detected_at_statement_start[USE-USE mydb]` | passed | passed | passed | passed | same |
| `tests/test_mutable_sql_detector.py::TestStatementStartKeywordFullCoverageMatrix::test_keyword_detected_at_statement_start[XA-XA START 'xid']` | passed | passed | passed | passed | same |
| `tests/test_mutable_sql_detector.py::TestStatementStartKeywordFullCoverageMatrix::test_keyword_detected_lowercase[BEGIN-BEGIN]` | passed | passed | passed | passed | same |
| `tests/test_mutable_sql_detector.py::TestStatementStartKeywordFullCoverageMatrix::test_keyword_detected_lowercase[BINLOG-BINLOG 'base64encodedevent']` | passed | passed | passed | passed | same |
| `tests/test_mutable_sql_detector.py::TestStatementStartKeywordFullCoverageMatrix::test_keyword_detected_lowercase[CACHE-CACHE INDEX t IN kc]` | passed | passed | passed | passed | same |
| `tests/test_mutable_sql_detector.py::TestStatementStartKeywordFullCoverageMatrix::test_keyword_detected_lowercase[CHANGE-CHANGE REPLICATION SOURCE TO SOURCE_HOST = 'h']` | passed | passed | passed | passed | same |
| `tests/test_mutable_sql_detector.py::TestStatementStartKeywordFullCoverageMatrix::test_keyword_detected_lowercase[CLONE-CLONE INSTANCE FROM 'user'@'host':3306 IDENTIFIED BY 'pw']` | passed | passed | passed | passed | same |
| `tests/test_mutable_sql_detector.py::TestStatementStartKeywordFullCoverageMatrix::test_keyword_detected_lowercase[COMMIT-COMMIT]` | passed | passed | passed | passed | same |
| `tests/test_mutable_sql_detector.py::TestStatementStartKeywordFullCoverageMatrix::test_keyword_detected_lowercase[DO-DO GET_LOCK('t', 60)]` | passed | passed | passed | passed | same |
| `tests/test_mutable_sql_detector.py::TestStatementStartKeywordFullCoverageMatrix::test_keyword_detected_lowercase[IMPORT-IMPORT TABLE FROM 't.sdi']` | passed | passed | passed | passed | same |
| `tests/test_mutable_sql_detector.py::TestStatementStartKeywordFullCoverageMatrix::test_keyword_detected_lowercase[LOAD INDEX-LOAD INDEX INTO CACHE t]` | passed | passed | passed | passed | same |
| `tests/test_mutable_sql_detector.py::TestStatementStartKeywordFullCoverageMatrix::test_keyword_detected_lowercase[PURGE-PURGE BINARY LOGS TO 'mysql-bin.000001']` | passed | passed | passed | passed | same |
| `tests/test_mutable_sql_detector.py::TestStatementStartKeywordFullCoverageMatrix::test_keyword_detected_lowercase[RELEASE-RELEASE SAVEPOINT sp1]` | passed | passed | passed | passed | same |
| `tests/test_mutable_sql_detector.py::TestStatementStartKeywordFullCoverageMatrix::test_keyword_detected_lowercase[REPLACE-REPLACE t SET id = 1]` | passed | passed | passed | passed | same |
| `tests/test_mutable_sql_detector.py::TestStatementStartKeywordFullCoverageMatrix::test_keyword_detected_lowercase[RESTART-RESTART]` | passed | passed | passed | passed | same |
| `tests/test_mutable_sql_detector.py::TestStatementStartKeywordFullCoverageMatrix::test_keyword_detected_lowercase[ROLLBACK-ROLLBACK TO SAVEPOINT sp1]` | passed | passed | passed | passed | same |
| `tests/test_mutable_sql_detector.py::TestStatementStartKeywordFullCoverageMatrix::test_keyword_detected_lowercase[SAVEPOINT-SAVEPOINT sp1]` | passed | passed | passed | passed | same |
| `tests/test_mutable_sql_detector.py::TestStatementStartKeywordFullCoverageMatrix::test_keyword_detected_lowercase[SHUTDOWN-SHUTDOWN]` | passed | passed | passed | passed | same |
| `tests/test_mutable_sql_detector.py::TestStatementStartKeywordFullCoverageMatrix::test_keyword_detected_lowercase[START-START TRANSACTION]` | passed | passed | passed | passed | same |
| `tests/test_mutable_sql_detector.py::TestStatementStartKeywordFullCoverageMatrix::test_keyword_detected_lowercase[STOP-STOP REPLICA]` | passed | passed | passed | passed | same |
| `tests/test_mutable_sql_detector.py::TestStatementStartKeywordFullCoverageMatrix::test_keyword_detected_lowercase[USE-USE mydb]` | passed | passed | passed | passed | same |
| `tests/test_mutable_sql_detector.py::TestStatementStartKeywordFullCoverageMatrix::test_keyword_detected_lowercase[XA-XA START 'xid']` | passed | passed | passed | passed | same |
| `tests/test_mutable_sql_detector.py::TestStatementStartKeywordFullCoverageMatrix::test_keyword_detected_after_semicolon[BEGIN-BEGIN]` | passed | passed | passed | passed | same |
| `tests/test_mutable_sql_detector.py::TestStatementStartKeywordFullCoverageMatrix::test_keyword_detected_after_semicolon[BINLOG-BINLOG 'base64encodedevent']` | passed | passed | passed | passed | same |
| `tests/test_mutable_sql_detector.py::TestStatementStartKeywordFullCoverageMatrix::test_keyword_detected_after_semicolon[CACHE-CACHE INDEX t IN kc]` | passed | passed | passed | passed | same |
| `tests/test_mutable_sql_detector.py::TestStatementStartKeywordFullCoverageMatrix::test_keyword_detected_after_semicolon[CHANGE-CHANGE REPLICATION SOURCE TO SOURCE_HOST = 'h']` | passed | passed | passed | passed | same |
| `tests/test_mutable_sql_detector.py::TestStatementStartKeywordFullCoverageMatrix::test_keyword_detected_after_semicolon[CLONE-CLONE INSTANCE FROM 'user'@'host':3306 IDENTIFIED BY 'pw']` | passed | passed | passed | passed | same |
| `tests/test_mutable_sql_detector.py::TestStatementStartKeywordFullCoverageMatrix::test_keyword_detected_after_semicolon[COMMIT-COMMIT]` | passed | passed | passed | passed | same |
| `tests/test_mutable_sql_detector.py::TestStatementStartKeywordFullCoverageMatrix::test_keyword_detected_after_semicolon[DO-DO GET_LOCK('t', 60)]` | passed | passed | passed | passed | same |
| `tests/test_mutable_sql_detector.py::TestStatementStartKeywordFullCoverageMatrix::test_keyword_detected_after_semicolon[IMPORT-IMPORT TABLE FROM 't.sdi']` | passed | passed | passed | passed | same |
| `tests/test_mutable_sql_detector.py::TestStatementStartKeywordFullCoverageMatrix::test_keyword_detected_after_semicolon[LOAD INDEX-LOAD INDEX INTO CACHE t]` | passed | passed | passed | passed | same |
| `tests/test_mutable_sql_detector.py::TestStatementStartKeywordFullCoverageMatrix::test_keyword_detected_after_semicolon[PURGE-PURGE BINARY LOGS TO 'mysql-bin.000001']` | passed | passed | passed | passed | same |
| `tests/test_mutable_sql_detector.py::TestStatementStartKeywordFullCoverageMatrix::test_keyword_detected_after_semicolon[RELEASE-RELEASE SAVEPOINT sp1]` | passed | passed | passed | passed | same |
| `tests/test_mutable_sql_detector.py::TestStatementStartKeywordFullCoverageMatrix::test_keyword_detected_after_semicolon[REPLACE-REPLACE t SET id = 1]` | passed | passed | passed | passed | same |
| `tests/test_mutable_sql_detector.py::TestStatementStartKeywordFullCoverageMatrix::test_keyword_detected_after_semicolon[RESTART-RESTART]` | passed | passed | passed | passed | same |
| `tests/test_mutable_sql_detector.py::TestStatementStartKeywordFullCoverageMatrix::test_keyword_detected_after_semicolon[ROLLBACK-ROLLBACK TO SAVEPOINT sp1]` | passed | passed | passed | passed | same |
| `tests/test_mutable_sql_detector.py::TestStatementStartKeywordFullCoverageMatrix::test_keyword_detected_after_semicolon[SAVEPOINT-SAVEPOINT sp1]` | passed | passed | passed | passed | same |
| `tests/test_mutable_sql_detector.py::TestStatementStartKeywordFullCoverageMatrix::test_keyword_detected_after_semicolon[SHUTDOWN-SHUTDOWN]` | passed | passed | passed | passed | same |
| `tests/test_mutable_sql_detector.py::TestStatementStartKeywordFullCoverageMatrix::test_keyword_detected_after_semicolon[START-START TRANSACTION]` | passed | passed | passed | passed | same |
| `tests/test_mutable_sql_detector.py::TestStatementStartKeywordFullCoverageMatrix::test_keyword_detected_after_semicolon[STOP-STOP REPLICA]` | passed | passed | passed | passed | same |
| `tests/test_mutable_sql_detector.py::TestStatementStartKeywordFullCoverageMatrix::test_keyword_detected_after_semicolon[USE-USE mydb]` | passed | passed | passed | passed | same |
| `tests/test_mutable_sql_detector.py::TestStatementStartKeywordFullCoverageMatrix::test_keyword_detected_after_semicolon[XA-XA START 'xid']` | passed | passed | passed | passed | same |
| `tests/test_mutable_sql_detector.py::TestStatementStartKeywordFullCoverageMatrix::test_keyword_detected_after_bare_leading_semicolon[BEGIN]` | passed | passed | passed | passed | same |
| `tests/test_mutable_sql_detector.py::TestStatementStartKeywordFullCoverageMatrix::test_keyword_detected_after_bare_leading_semicolon[BINLOG]` | passed | passed | passed | passed | same |
| `tests/test_mutable_sql_detector.py::TestStatementStartKeywordFullCoverageMatrix::test_keyword_detected_after_bare_leading_semicolon[CACHE]` | passed | passed | passed | passed | same |
| `tests/test_mutable_sql_detector.py::TestStatementStartKeywordFullCoverageMatrix::test_keyword_detected_after_bare_leading_semicolon[CHANGE]` | passed | passed | passed | passed | same |
| `tests/test_mutable_sql_detector.py::TestStatementStartKeywordFullCoverageMatrix::test_keyword_detected_after_bare_leading_semicolon[CLONE]` | passed | passed | passed | passed | same |
| `tests/test_mutable_sql_detector.py::TestStatementStartKeywordFullCoverageMatrix::test_keyword_detected_after_bare_leading_semicolon[COMMIT]` | passed | passed | passed | passed | same |
| `tests/test_mutable_sql_detector.py::TestStatementStartKeywordFullCoverageMatrix::test_keyword_detected_after_bare_leading_semicolon[DO]` | passed | passed | passed | passed | same |
| `tests/test_mutable_sql_detector.py::TestStatementStartKeywordFullCoverageMatrix::test_keyword_detected_after_bare_leading_semicolon[IMPORT]` | passed | passed | passed | passed | same |
| `tests/test_mutable_sql_detector.py::TestStatementStartKeywordFullCoverageMatrix::test_keyword_detected_after_bare_leading_semicolon[LOAD INDEX]` | passed | passed | passed | passed | same |
| `tests/test_mutable_sql_detector.py::TestStatementStartKeywordFullCoverageMatrix::test_keyword_detected_after_bare_leading_semicolon[PURGE]` | passed | passed | passed | passed | same |
| `tests/test_mutable_sql_detector.py::TestStatementStartKeywordFullCoverageMatrix::test_keyword_detected_after_bare_leading_semicolon[RELEASE]` | passed | passed | passed | passed | same |
| `tests/test_mutable_sql_detector.py::TestStatementStartKeywordFullCoverageMatrix::test_keyword_detected_after_bare_leading_semicolon[REPLACE]` | passed | passed | passed | passed | same |
| `tests/test_mutable_sql_detector.py::TestStatementStartKeywordFullCoverageMatrix::test_keyword_detected_after_bare_leading_semicolon[RESTART]` | passed | passed | passed | passed | same |
| `tests/test_mutable_sql_detector.py::TestStatementStartKeywordFullCoverageMatrix::test_keyword_detected_after_bare_leading_semicolon[ROLLBACK]` | passed | passed | passed | passed | same |
| `tests/test_mutable_sql_detector.py::TestStatementStartKeywordFullCoverageMatrix::test_keyword_detected_after_bare_leading_semicolon[SAVEPOINT]` | passed | passed | passed | passed | same |
| `tests/test_mutable_sql_detector.py::TestStatementStartKeywordFullCoverageMatrix::test_keyword_detected_after_bare_leading_semicolon[SHUTDOWN]` | passed | passed | passed | passed | same |
| `tests/test_mutable_sql_detector.py::TestStatementStartKeywordFullCoverageMatrix::test_keyword_detected_after_bare_leading_semicolon[START]` | passed | passed | passed | passed | same |
| `tests/test_mutable_sql_detector.py::TestStatementStartKeywordFullCoverageMatrix::test_keyword_detected_after_bare_leading_semicolon[STOP]` | passed | passed | passed | passed | same |
| `tests/test_mutable_sql_detector.py::TestStatementStartKeywordFullCoverageMatrix::test_keyword_detected_after_bare_leading_semicolon[USE]` | passed | passed | passed | passed | same |
| `tests/test_mutable_sql_detector.py::TestStatementStartKeywordFullCoverageMatrix::test_keyword_detected_after_bare_leading_semicolon[XA]` | passed | passed | passed | passed | same |
| `tests/test_mutable_sql_detector.py::TestStatementStartKeywordFullCoverageMatrix::test_keyword_in_string_literal_is_not_flagged[BEGIN]` | passed | passed | passed | passed | same |
| `tests/test_mutable_sql_detector.py::TestStatementStartKeywordFullCoverageMatrix::test_keyword_in_string_literal_is_not_flagged[BINLOG]` | passed | passed | passed | passed | same |
| `tests/test_mutable_sql_detector.py::TestStatementStartKeywordFullCoverageMatrix::test_keyword_in_string_literal_is_not_flagged[CACHE]` | passed | passed | passed | passed | same |
| `tests/test_mutable_sql_detector.py::TestStatementStartKeywordFullCoverageMatrix::test_keyword_in_string_literal_is_not_flagged[CHANGE]` | passed | passed | passed | passed | same |
| `tests/test_mutable_sql_detector.py::TestStatementStartKeywordFullCoverageMatrix::test_keyword_in_string_literal_is_not_flagged[CLONE]` | passed | passed | passed | passed | same |
| `tests/test_mutable_sql_detector.py::TestStatementStartKeywordFullCoverageMatrix::test_keyword_in_string_literal_is_not_flagged[COMMIT]` | passed | passed | passed | passed | same |
| `tests/test_mutable_sql_detector.py::TestStatementStartKeywordFullCoverageMatrix::test_keyword_in_string_literal_is_not_flagged[DO]` | passed | passed | passed | passed | same |
| `tests/test_mutable_sql_detector.py::TestStatementStartKeywordFullCoverageMatrix::test_keyword_in_string_literal_is_not_flagged[IMPORT]` | passed | passed | passed | passed | same |
| `tests/test_mutable_sql_detector.py::TestStatementStartKeywordFullCoverageMatrix::test_keyword_in_string_literal_is_not_flagged[LOAD INDEX]` | passed | passed | passed | passed | same |
| `tests/test_mutable_sql_detector.py::TestStatementStartKeywordFullCoverageMatrix::test_keyword_in_string_literal_is_not_flagged[PURGE]` | passed | passed | passed | passed | same |
| `tests/test_mutable_sql_detector.py::TestStatementStartKeywordFullCoverageMatrix::test_keyword_in_string_literal_is_not_flagged[RELEASE]` | passed | passed | passed | passed | same |
| `tests/test_mutable_sql_detector.py::TestStatementStartKeywordFullCoverageMatrix::test_keyword_in_string_literal_is_not_flagged[REPLACE]` | passed | passed | passed | passed | same |
| `tests/test_mutable_sql_detector.py::TestStatementStartKeywordFullCoverageMatrix::test_keyword_in_string_literal_is_not_flagged[RESTART]` | passed | passed | passed | passed | same |
| `tests/test_mutable_sql_detector.py::TestStatementStartKeywordFullCoverageMatrix::test_keyword_in_string_literal_is_not_flagged[ROLLBACK]` | passed | passed | passed | passed | same |
| `tests/test_mutable_sql_detector.py::TestStatementStartKeywordFullCoverageMatrix::test_keyword_in_string_literal_is_not_flagged[SAVEPOINT]` | passed | passed | passed | passed | same |
| `tests/test_mutable_sql_detector.py::TestStatementStartKeywordFullCoverageMatrix::test_keyword_in_string_literal_is_not_flagged[SHUTDOWN]` | passed | passed | passed | passed | same |
| `tests/test_mutable_sql_detector.py::TestStatementStartKeywordFullCoverageMatrix::test_keyword_in_string_literal_is_not_flagged[START]` | passed | passed | passed | passed | same |
| `tests/test_mutable_sql_detector.py::TestStatementStartKeywordFullCoverageMatrix::test_keyword_in_string_literal_is_not_flagged[STOP]` | passed | passed | passed | passed | same |
| `tests/test_mutable_sql_detector.py::TestStatementStartKeywordFullCoverageMatrix::test_keyword_in_string_literal_is_not_flagged[USE]` | passed | passed | passed | passed | same |
| `tests/test_mutable_sql_detector.py::TestStatementStartKeywordFullCoverageMatrix::test_keyword_in_string_literal_is_not_flagged[XA]` | passed | passed | passed | passed | same |
| `tests/test_mutable_sql_detector.py::TestStatementStartKeywordFullCoverageMatrix::test_keyword_as_identifier_prefix_is_not_flagged[BEGIN]` | passed | passed | passed | passed | same |
| `tests/test_mutable_sql_detector.py::TestStatementStartKeywordFullCoverageMatrix::test_keyword_as_identifier_prefix_is_not_flagged[BINLOG]` | passed | passed | passed | passed | same |
| `tests/test_mutable_sql_detector.py::TestStatementStartKeywordFullCoverageMatrix::test_keyword_as_identifier_prefix_is_not_flagged[CACHE]` | passed | passed | passed | passed | same |
| `tests/test_mutable_sql_detector.py::TestStatementStartKeywordFullCoverageMatrix::test_keyword_as_identifier_prefix_is_not_flagged[CHANGE]` | passed | passed | passed | passed | same |
| `tests/test_mutable_sql_detector.py::TestStatementStartKeywordFullCoverageMatrix::test_keyword_as_identifier_prefix_is_not_flagged[CLONE]` | passed | passed | passed | passed | same |
| `tests/test_mutable_sql_detector.py::TestStatementStartKeywordFullCoverageMatrix::test_keyword_as_identifier_prefix_is_not_flagged[COMMIT]` | passed | passed | passed | passed | same |
| `tests/test_mutable_sql_detector.py::TestStatementStartKeywordFullCoverageMatrix::test_keyword_as_identifier_prefix_is_not_flagged[DO]` | passed | passed | passed | passed | same |
| `tests/test_mutable_sql_detector.py::TestStatementStartKeywordFullCoverageMatrix::test_keyword_as_identifier_prefix_is_not_flagged[IMPORT]` | passed | passed | passed | passed | same |
| `tests/test_mutable_sql_detector.py::TestStatementStartKeywordFullCoverageMatrix::test_keyword_as_identifier_prefix_is_not_flagged[LOAD INDEX]` | passed | passed | passed | passed | same |
| `tests/test_mutable_sql_detector.py::TestStatementStartKeywordFullCoverageMatrix::test_keyword_as_identifier_prefix_is_not_flagged[PURGE]` | passed | passed | passed | passed | same |
| `tests/test_mutable_sql_detector.py::TestStatementStartKeywordFullCoverageMatrix::test_keyword_as_identifier_prefix_is_not_flagged[RELEASE]` | passed | passed | passed | passed | same |
| `tests/test_mutable_sql_detector.py::TestStatementStartKeywordFullCoverageMatrix::test_keyword_as_identifier_prefix_is_not_flagged[REPLACE]` | passed | passed | passed | passed | same |
| `tests/test_mutable_sql_detector.py::TestStatementStartKeywordFullCoverageMatrix::test_keyword_as_identifier_prefix_is_not_flagged[RESTART]` | passed | passed | passed | passed | same |
| `tests/test_mutable_sql_detector.py::TestStatementStartKeywordFullCoverageMatrix::test_keyword_as_identifier_prefix_is_not_flagged[ROLLBACK]` | passed | passed | passed | passed | same |
| `tests/test_mutable_sql_detector.py::TestStatementStartKeywordFullCoverageMatrix::test_keyword_as_identifier_prefix_is_not_flagged[SAVEPOINT]` | passed | passed | passed | passed | same |
| `tests/test_mutable_sql_detector.py::TestStatementStartKeywordFullCoverageMatrix::test_keyword_as_identifier_prefix_is_not_flagged[SHUTDOWN]` | passed | passed | passed | passed | same |
| `tests/test_mutable_sql_detector.py::TestStatementStartKeywordFullCoverageMatrix::test_keyword_as_identifier_prefix_is_not_flagged[START]` | passed | passed | passed | passed | same |
| `tests/test_mutable_sql_detector.py::TestStatementStartKeywordFullCoverageMatrix::test_keyword_as_identifier_prefix_is_not_flagged[STOP]` | passed | passed | passed | passed | same |
| `tests/test_mutable_sql_detector.py::TestStatementStartKeywordFullCoverageMatrix::test_keyword_as_identifier_prefix_is_not_flagged[USE]` | passed | passed | passed | passed | same |
| `tests/test_mutable_sql_detector.py::TestStatementStartKeywordFullCoverageMatrix::test_keyword_as_identifier_prefix_is_not_flagged[XA]` | passed | passed | passed | passed | same |
| `tests/test_mutable_sql_detector.py::TestStatementStartKeywordFullCoverageMatrix::test_read_query_with_keyword_only_as_data_is_allowed[BEGIN]` | passed | passed | passed | passed | same |
| `tests/test_mutable_sql_detector.py::TestStatementStartKeywordFullCoverageMatrix::test_read_query_with_keyword_only_as_data_is_allowed[BINLOG]` | passed | passed | passed | passed | same |
| `tests/test_mutable_sql_detector.py::TestStatementStartKeywordFullCoverageMatrix::test_read_query_with_keyword_only_as_data_is_allowed[CACHE]` | passed | passed | passed | passed | same |
| `tests/test_mutable_sql_detector.py::TestStatementStartKeywordFullCoverageMatrix::test_read_query_with_keyword_only_as_data_is_allowed[CHANGE]` | passed | passed | passed | passed | same |
| `tests/test_mutable_sql_detector.py::TestStatementStartKeywordFullCoverageMatrix::test_read_query_with_keyword_only_as_data_is_allowed[CLONE]` | passed | passed | passed | passed | same |
| `tests/test_mutable_sql_detector.py::TestStatementStartKeywordFullCoverageMatrix::test_read_query_with_keyword_only_as_data_is_allowed[COMMIT]` | passed | passed | passed | passed | same |
| `tests/test_mutable_sql_detector.py::TestStatementStartKeywordFullCoverageMatrix::test_read_query_with_keyword_only_as_data_is_allowed[DO]` | passed | passed | passed | passed | same |
| `tests/test_mutable_sql_detector.py::TestStatementStartKeywordFullCoverageMatrix::test_read_query_with_keyword_only_as_data_is_allowed[IMPORT]` | passed | passed | passed | passed | same |
| `tests/test_mutable_sql_detector.py::TestStatementStartKeywordFullCoverageMatrix::test_read_query_with_keyword_only_as_data_is_allowed[LOAD INDEX]` | passed | passed | passed | passed | same |
| `tests/test_mutable_sql_detector.py::TestStatementStartKeywordFullCoverageMatrix::test_read_query_with_keyword_only_as_data_is_allowed[PURGE]` | passed | passed | passed | passed | same |
| `tests/test_mutable_sql_detector.py::TestStatementStartKeywordFullCoverageMatrix::test_read_query_with_keyword_only_as_data_is_allowed[RELEASE]` | passed | passed | passed | passed | same |
| `tests/test_mutable_sql_detector.py::TestStatementStartKeywordFullCoverageMatrix::test_read_query_with_keyword_only_as_data_is_allowed[REPLACE]` | passed | passed | passed | passed | same |
| `tests/test_mutable_sql_detector.py::TestStatementStartKeywordFullCoverageMatrix::test_read_query_with_keyword_only_as_data_is_allowed[RESTART]` | passed | passed | passed | passed | same |
| `tests/test_mutable_sql_detector.py::TestStatementStartKeywordFullCoverageMatrix::test_read_query_with_keyword_only_as_data_is_allowed[ROLLBACK]` | passed | passed | passed | passed | same |
| `tests/test_mutable_sql_detector.py::TestStatementStartKeywordFullCoverageMatrix::test_read_query_with_keyword_only_as_data_is_allowed[SAVEPOINT]` | passed | passed | passed | passed | same |
| `tests/test_mutable_sql_detector.py::TestStatementStartKeywordFullCoverageMatrix::test_read_query_with_keyword_only_as_data_is_allowed[SHUTDOWN]` | passed | passed | passed | passed | same |
| `tests/test_mutable_sql_detector.py::TestStatementStartKeywordFullCoverageMatrix::test_read_query_with_keyword_only_as_data_is_allowed[START]` | passed | passed | passed | passed | same |
| `tests/test_mutable_sql_detector.py::TestStatementStartKeywordFullCoverageMatrix::test_read_query_with_keyword_only_as_data_is_allowed[STOP]` | passed | passed | passed | passed | same |
| `tests/test_mutable_sql_detector.py::TestStatementStartKeywordFullCoverageMatrix::test_read_query_with_keyword_only_as_data_is_allowed[USE]` | passed | passed | passed | passed | same |
| `tests/test_mutable_sql_detector.py::TestStatementStartKeywordFullCoverageMatrix::test_read_query_with_keyword_only_as_data_is_allowed[XA]` | passed | passed | passed | passed | same |
| `tests/test_mutable_sql_detector.py::TestStatementStartStringLiteralFalsePositives::test_do_inside_string_literal_is_not_flagged` | passed | passed | passed | passed | same |
| `tests/test_mutable_sql_detector.py::TestStatementStartStringLiteralFalsePositives::test_start_inside_string_literal_is_not_flagged` | passed | passed | passed | passed | same |
| `tests/test_mutable_sql_detector.py::TestStatementStartStringLiteralFalsePositives::test_stop_inside_string_literal_is_not_flagged` | passed | passed | passed | passed | same |
| `tests/test_mutable_sql_detector.py::TestStatementStartStringLiteralFalsePositives::test_change_inside_string_literal_is_not_flagged` | passed | passed | passed | passed | same |
| `tests/test_mutable_sql_detector.py::TestStatementStartStringLiteralFalsePositives::test_release_inside_string_literal_is_not_flagged` | passed | passed | passed | passed | same |
| `tests/test_mutable_sql_detector.py::TestStatementStartStringLiteralFalsePositives::test_commit_inside_string_literal_is_not_flagged` | passed | passed | passed | passed | same |
| `tests/test_mutable_sql_detector.py::TestStatementStartStringLiteralFalsePositives::test_begin_inside_string_literal_is_not_flagged` | passed | passed | passed | passed | same |
| `tests/test_mutable_sql_detector.py::TestStatementStartStringLiteralFalsePositives::test_replace_function_call_is_not_flagged` | passed | passed | passed | passed | same |
| `tests/test_mutable_sql_detector.py::TestStatementStartStringLiteralFalsePositives::test_multiple_keywords_as_data_in_one_read_is_not_flagged` | passed | passed | passed | passed | same |
| `tests/test_mutable_sql_detector.py::TestDoStatementEdgeCases::test_do_bare_is_detected` | passed | passed | passed | passed | same |
| `tests/test_mutable_sql_detector.py::TestDoStatementEdgeCases::test_do_no_space_before_paren_is_detected` | passed | passed | passed | passed | same |
| `tests/test_mutable_sql_detector.py::TestDoStatementEdgeCases::test_do_tab_separator_is_detected` | passed | passed | passed | passed | same |
| `tests/test_mutable_sql_detector.py::TestDoStatementEdgeCases::test_do_crlf_leading_is_detected` | passed | passed | passed | passed | same |
| `tests/test_mutable_sql_detector.py::TestDoStatementEdgeCases::test_do_comment_between_keyword_and_expr_is_detected` | passed | passed | passed | passed | same |
| `tests/test_mutable_sql_detector.py::TestDoStatementEdgeCases::test_do_line_comment_after_keyword_is_detected` | passed | passed | passed | passed | same |
| `tests/test_mutable_sql_detector.py::TestDoStatementEdgeCases::test_do_trailing_comment_is_detected` | passed | passed | passed | passed | same |
| `tests/test_mutable_sql_detector.py::TestDoStatementEdgeCases::test_do_trailing_semicolon_is_detected` | passed | passed | passed | passed | same |
| `tests/test_mutable_sql_detector.py::TestDoStatementEdgeCases::test_do_after_semicolon_no_space_is_detected` | passed | passed | passed | passed | same |
| `tests/test_mutable_sql_detector.py::TestDoStatementEdgeCases::test_do_after_multiple_leading_semicolons_is_detected` | passed | passed | passed | passed | same |
| `tests/test_mutable_sql_detector.py::TestDoStatementEdgeCases::test_do_conditional_comment_is_rejected` | passed | passed | passed | passed | same |
| `tests/test_mutable_sql_detector.py::TestDoStatementEdgeCases::test_split_do_identifier_is_not_flagged` | passed | passed | passed | passed | same |
| `tests/test_mutable_sql_detector.py::TestDoStatementEdgeCases::test_paren_wrapped_do_is_not_flagged` | passed | passed | passed | passed | same |
| `tests/test_mutable_sql_detector.py::TestDoStatementEdgeCases::test_do_substrings_are_not_flagged` | passed | passed | passed | passed | same |
| `tests/test_mutable_sql_detector.py::TestDoStatementEdgeCases::test_do_as_trailing_word_in_string_is_not_flagged` | passed | passed | passed | passed | same |
| `tests/test_mutable_sql_detector.py::TestDoStatementEdgeCases::test_show_variables_like_undo_is_allowed` | passed | passed | passed | passed | same |
| `tests/test_mutable_sql_detector.py::TestDoAsActionClauseIsCoveredByOuterVerb::test_alter_event_with_do_delete_is_blocked_by_alter` | passed | passed | passed | passed | same |
| `tests/test_mutable_sql_detector.py::TestDoAsActionClauseIsCoveredByOuterVerb::test_create_event_with_do_is_blocked_by_create` | passed | passed | passed | passed | same |
| `tests/test_mutable_sql_detector.py::TestDoAsActionClauseIsCoveredByOuterVerb::test_declare_handler_do_set_is_blocked_by_handler_and_set` | passed | passed | passed | passed | same |
| `tests/test_mutable_sql_detector.py::TestDoAsActionClauseIsCoveredByOuterVerb::test_while_do_placeholder_body_is_not_flagged_as_do` | passed | passed | passed | passed | same |
| `tests/test_mutable_sql_detector.py::TestDoAsActionClauseIsCoveredByOuterVerb::test_while_do_with_real_mutation_is_blocked_by_body` | passed | passed | passed | passed | same |
| `tests/test_mutable_sql_detector.py::TestNewKeywordAdditionalFalsePositives::test_keywords_in_in_list_are_not_flagged` | passed | passed | passed | passed | same |
| `tests/test_mutable_sql_detector.py::TestNewKeywordAdditionalFalsePositives::test_keywords_as_aliases_are_not_flagged` | passed | passed | passed | passed | same |
| `tests/test_mutable_sql_detector.py::TestNewKeywordAdditionalFalsePositives::test_backticked_keyword_identifiers_are_not_flagged` | passed | passed | passed | passed | same |
| `tests/test_mutable_sql_detector.py::TestNewKeywordAdditionalFalsePositives::test_keyword_prefixed_identifiers_are_not_flagged` | passed | passed | passed | passed | same |
| `tests/test_mutable_sql_detector.py::TestNewKeywordAdditionalFalsePositives::test_keyword_substring_in_like_is_allowed` | passed | passed | passed | passed | same |
| `tests/test_mutable_sql_detector.py::TestSemicolonInStringLiteralOverBlock::test_semicolon_in_string_is_rejected` | passed | passed | passed | passed | same |
| `tests/test_mutable_sql_detector.py::TestLeadingCommentObfuscationIsStripped::test_leading_comment_or_ws_does_not_hide_verb[DO GET_LOCK('x', 60)-]` | passed | passed | passed | passed | same |
| `tests/test_mutable_sql_detector.py::TestLeadingCommentObfuscationIsStripped::test_leading_comment_or_ws_does_not_hide_verb[DO GET_LOCK('x', 60)--- c\n]` | passed | passed | passed | passed | same |
| `tests/test_mutable_sql_detector.py::TestLeadingCommentObfuscationIsStripped::test_leading_comment_or_ws_does_not_hide_verb[DO GET_LOCK('x', 60)---\n]` | passed | passed | passed | passed | same |
| `tests/test_mutable_sql_detector.py::TestLeadingCommentObfuscationIsStripped::test_leading_comment_or_ws_does_not_hide_verb[DO GET_LOCK('x', 60)-/* c */]` | passed | passed | passed | passed | same |
| `tests/test_mutable_sql_detector.py::TestLeadingCommentObfuscationIsStripped::test_leading_comment_or_ws_does_not_hide_verb[DO GET_LOCK('x', 60)-/* c */ ]` | passed | passed | passed | passed | same |
| `tests/test_mutable_sql_detector.py::TestLeadingCommentObfuscationIsStripped::test_leading_comment_or_ws_does_not_hide_verb[DO GET_LOCK('x', 60)-# c\n]` | passed | passed | passed | passed | same |
| `tests/test_mutable_sql_detector.py::TestLeadingCommentObfuscationIsStripped::test_leading_comment_or_ws_does_not_hide_verb[DO GET_LOCK('x', 60)-#\n]` | passed | passed | passed | passed | same |
| `tests/test_mutable_sql_detector.py::TestLeadingCommentObfuscationIsStripped::test_leading_comment_or_ws_does_not_hide_verb[DO GET_LOCK('x', 60)-#c\n]` | passed | passed | passed | passed | same |
| `tests/test_mutable_sql_detector.py::TestLeadingCommentObfuscationIsStripped::test_leading_comment_or_ws_does_not_hide_verb[DO GET_LOCK('x', 60)-#x\n]` | passed | passed | passed | passed | same |
| `tests/test_mutable_sql_detector.py::TestLeadingCommentObfuscationIsStripped::test_leading_comment_or_ws_does_not_hide_verb[DO GET_LOCK('x', 60)-   \n\t]` | passed | passed | passed | passed | same |
| `tests/test_mutable_sql_detector.py::TestLeadingCommentObfuscationIsStripped::test_leading_comment_or_ws_does_not_hide_verb[SHUTDOWN-]` | passed | passed | passed | passed | same |
| `tests/test_mutable_sql_detector.py::TestLeadingCommentObfuscationIsStripped::test_leading_comment_or_ws_does_not_hide_verb[SHUTDOWN--- c\n]` | passed | passed | passed | passed | same |
| `tests/test_mutable_sql_detector.py::TestLeadingCommentObfuscationIsStripped::test_leading_comment_or_ws_does_not_hide_verb[SHUTDOWN---\n]` | passed | passed | passed | passed | same |
| `tests/test_mutable_sql_detector.py::TestLeadingCommentObfuscationIsStripped::test_leading_comment_or_ws_does_not_hide_verb[SHUTDOWN-/* c */]` | passed | passed | passed | passed | same |
| `tests/test_mutable_sql_detector.py::TestLeadingCommentObfuscationIsStripped::test_leading_comment_or_ws_does_not_hide_verb[SHUTDOWN-/* c */ ]` | passed | passed | passed | passed | same |
| `tests/test_mutable_sql_detector.py::TestLeadingCommentObfuscationIsStripped::test_leading_comment_or_ws_does_not_hide_verb[SHUTDOWN-# c\n]` | passed | passed | passed | passed | same |
| `tests/test_mutable_sql_detector.py::TestLeadingCommentObfuscationIsStripped::test_leading_comment_or_ws_does_not_hide_verb[SHUTDOWN-#\n]` | passed | passed | passed | passed | same |
| `tests/test_mutable_sql_detector.py::TestLeadingCommentObfuscationIsStripped::test_leading_comment_or_ws_does_not_hide_verb[SHUTDOWN-#c\n]` | passed | passed | passed | passed | same |
| `tests/test_mutable_sql_detector.py::TestLeadingCommentObfuscationIsStripped::test_leading_comment_or_ws_does_not_hide_verb[SHUTDOWN-#x\n]` | passed | passed | passed | passed | same |
| `tests/test_mutable_sql_detector.py::TestLeadingCommentObfuscationIsStripped::test_leading_comment_or_ws_does_not_hide_verb[SHUTDOWN-   \n\t]` | passed | passed | passed | passed | same |
| `tests/test_mutable_sql_detector.py::TestLeadingCommentObfuscationIsStripped::test_leading_comment_or_ws_does_not_hide_verb[START REPLICA-]` | passed | passed | passed | passed | same |
| `tests/test_mutable_sql_detector.py::TestLeadingCommentObfuscationIsStripped::test_leading_comment_or_ws_does_not_hide_verb[START REPLICA--- c\n]` | passed | passed | passed | passed | same |
| `tests/test_mutable_sql_detector.py::TestLeadingCommentObfuscationIsStripped::test_leading_comment_or_ws_does_not_hide_verb[START REPLICA---\n]` | passed | passed | passed | passed | same |
| `tests/test_mutable_sql_detector.py::TestLeadingCommentObfuscationIsStripped::test_leading_comment_or_ws_does_not_hide_verb[START REPLICA-/* c */]` | passed | passed | passed | passed | same |
| `tests/test_mutable_sql_detector.py::TestLeadingCommentObfuscationIsStripped::test_leading_comment_or_ws_does_not_hide_verb[START REPLICA-/* c */ ]` | passed | passed | passed | passed | same |
| `tests/test_mutable_sql_detector.py::TestLeadingCommentObfuscationIsStripped::test_leading_comment_or_ws_does_not_hide_verb[START REPLICA-# c\n]` | passed | passed | passed | passed | same |
| `tests/test_mutable_sql_detector.py::TestLeadingCommentObfuscationIsStripped::test_leading_comment_or_ws_does_not_hide_verb[START REPLICA-#\n]` | passed | passed | passed | passed | same |
| `tests/test_mutable_sql_detector.py::TestLeadingCommentObfuscationIsStripped::test_leading_comment_or_ws_does_not_hide_verb[START REPLICA-#c\n]` | passed | passed | passed | passed | same |
| `tests/test_mutable_sql_detector.py::TestLeadingCommentObfuscationIsStripped::test_leading_comment_or_ws_does_not_hide_verb[START REPLICA-#x\n]` | passed | passed | passed | passed | same |
| `tests/test_mutable_sql_detector.py::TestLeadingCommentObfuscationIsStripped::test_leading_comment_or_ws_does_not_hide_verb[START REPLICA-   \n\t]` | passed | passed | passed | passed | same |
| `tests/test_mutable_sql_detector.py::TestLeadingCommentObfuscationIsStripped::test_comment_before_verb_after_semicolon_is_detected[#c\n]` | passed | passed | passed | passed | same |
| `tests/test_mutable_sql_detector.py::TestLeadingCommentObfuscationIsStripped::test_comment_before_verb_after_semicolon_is_detected[#x\n]` | passed | passed | passed | passed | same |
| `tests/test_mutable_sql_detector.py::TestLeadingCommentObfuscationIsStripped::test_comment_before_verb_after_semicolon_is_detected[# \n]` | passed | passed | passed | passed | same |
| `tests/test_mutable_sql_detector.py::TestLeadingCommentObfuscationIsStripped::test_comment_before_verb_after_semicolon_is_detected[-- c\n]` | passed | passed | passed | passed | same |
| `tests/test_mutable_sql_detector.py::TestLeadingCommentObfuscationIsStripped::test_comment_before_verb_after_semicolon_is_detected[/* c */]` | passed | passed | passed | passed | same |
| `tests/test_mutable_sql_detector.py::TestLeadingCommentObfuscationIsStripped::test_hash_no_space_bypass_is_closed` | passed | passed | passed | passed | same |
| `tests/test_mutable_sql_detector.py::TestLeadingCommentObfuscationIsStripped::test_hash_inside_string_literal_is_not_a_false_positive` | passed | passed | passed | passed | same |
| `tests/test_mutable_sql_detector.py::TestSideEffectingFunctions::test_side_effecting_function_in_select_is_blocked[get_lock]` | passed | passed | passed | passed | same |
| `tests/test_mutable_sql_detector.py::TestSideEffectingFunctions::test_side_effecting_function_in_select_is_blocked[master_pos_wait]` | passed | passed | passed | passed | same |
| `tests/test_mutable_sql_detector.py::TestSideEffectingFunctions::test_side_effecting_function_in_select_is_blocked[release_all_locks]` | passed | passed | passed | passed | same |
| `tests/test_mutable_sql_detector.py::TestSideEffectingFunctions::test_side_effecting_function_in_select_is_blocked[release_lock]` | passed | passed | passed | passed | same |
| `tests/test_mutable_sql_detector.py::TestSideEffectingFunctions::test_side_effecting_function_in_select_is_blocked[source_pos_wait]` | passed | passed | passed | passed | same |
| `tests/test_mutable_sql_detector.py::TestSideEffectingFunctions::test_side_effecting_function_in_select_is_blocked[sys_eval]` | passed | passed | passed | passed | same |
| `tests/test_mutable_sql_detector.py::TestSideEffectingFunctions::test_side_effecting_function_in_select_is_blocked[sys_exec]` | passed | passed | passed | passed | same |
| `tests/test_mutable_sql_detector.py::TestSideEffectingFunctions::test_side_effecting_function_in_select_is_blocked[wait_for_executed_gtid_set]` | passed | passed | passed | passed | same |
| `tests/test_mutable_sql_detector.py::TestSideEffectingFunctions::test_side_effecting_function_in_select_is_blocked[wait_until_sql_thread_after_gtids]` | passed | passed | passed | passed | same |
| `tests/test_mutable_sql_detector.py::TestSideEffectingFunctions::test_side_effecting_function_case_insensitive[get_lock]` | passed | passed | passed | passed | same |
| `tests/test_mutable_sql_detector.py::TestSideEffectingFunctions::test_side_effecting_function_case_insensitive[master_pos_wait]` | passed | passed | passed | passed | same |
| `tests/test_mutable_sql_detector.py::TestSideEffectingFunctions::test_side_effecting_function_case_insensitive[release_all_locks]` | passed | passed | passed | passed | same |
| `tests/test_mutable_sql_detector.py::TestSideEffectingFunctions::test_side_effecting_function_case_insensitive[release_lock]` | passed | passed | passed | passed | same |
| `tests/test_mutable_sql_detector.py::TestSideEffectingFunctions::test_side_effecting_function_case_insensitive[source_pos_wait]` | passed | passed | passed | passed | same |
| `tests/test_mutable_sql_detector.py::TestSideEffectingFunctions::test_side_effecting_function_case_insensitive[sys_eval]` | passed | passed | passed | passed | same |
| `tests/test_mutable_sql_detector.py::TestSideEffectingFunctions::test_side_effecting_function_case_insensitive[sys_exec]` | passed | passed | passed | passed | same |
| `tests/test_mutable_sql_detector.py::TestSideEffectingFunctions::test_side_effecting_function_case_insensitive[wait_for_executed_gtid_set]` | passed | passed | passed | passed | same |
| `tests/test_mutable_sql_detector.py::TestSideEffectingFunctions::test_side_effecting_function_case_insensitive[wait_until_sql_thread_after_gtids]` | passed | passed | passed | passed | same |
| `tests/test_mutable_sql_detector.py::TestSideEffectingFunctions::test_do_and_select_get_lock_are_symmetric` | passed | passed | passed | passed | same |
| `tests/test_mutable_sql_detector.py::TestSideEffectingFunctions::test_get_lock_with_whitespace_before_paren_is_blocked` | passed | passed | passed | passed | same |
| `tests/test_mutable_sql_detector.py::TestSideEffectingFunctions::test_sys_exec_in_where_clause_is_blocked` | passed | passed | passed | passed | same |
| `tests/test_mutable_sql_detector.py::TestSideEffectingFunctions::test_last_insert_id_no_arg_is_allowed` | passed | passed | passed | passed | same |
| `tests/test_mutable_sql_detector.py::TestSideEffectingFunctions::test_last_insert_id_with_arg_is_blocked` | passed | passed | passed | passed | same |
| `tests/test_mutable_sql_detector.py::TestSideEffectingFunctions::test_last_insert_id_empty_parens_with_spaces_is_allowed` | passed | passed | passed | passed | same |
| `tests/test_mutable_sql_detector.py::TestSideEffectingFunctions::test_read_only_lock_status_probes_are_allowed` | passed | passed | passed | passed | same |
| `tests/test_mutable_sql_detector.py::TestSideEffectingFunctions::test_same_named_identifier_is_not_blocked` | passed | passed | passed | passed | same |
| `tests/test_mutable_sql_detector.py::TestSessionStateStatementVerbs::test_use_database_is_detected` | passed | passed | passed | passed | same |
| `tests/test_mutable_sql_detector.py::TestSessionStateStatementVerbs::test_cache_index_is_detected` | passed | passed | passed | passed | same |
| `tests/test_mutable_sql_detector.py::TestSessionStateStatementVerbs::test_load_index_into_cache_is_detected` | passed | passed | passed | passed | same |
| `tests/test_mutable_sql_detector.py::TestSessionStateStatementVerbs::test_use_after_semicolon_is_detected` | passed | passed | passed | passed | same |
| `tests/test_mutable_sql_detector.py::TestSessionStateStatementVerbs::test_use_index_optimizer_hint_is_not_flagged` | passed | passed | passed | passed | same |
| `tests/test_mutable_sql_detector.py::TestSessionStateStatementVerbs::test_force_and_ignore_index_hints_are_not_flagged` | passed | passed | passed | passed | same |
| `tests/test_mutable_sql_detector.py::TestSessionStateStatementVerbs::test_use_cache_prefixed_identifiers_are_not_flagged` | passed | passed | passed | passed | same |
| `tests/test_mutable_sql_detector.py::TestHashStripIsStringLiteralAware::test_hash_in_string_then_stacked_drop_is_detected` | passed | passed | passed | passed | same |
| `tests/test_mutable_sql_detector.py::TestHashStripIsStringLiteralAware::test_hash_only_string_then_stacked_drop_is_detected` | passed | passed | passed | passed | same |
| `tests/test_mutable_sql_detector.py::TestHashStripIsStringLiteralAware::test_hash_in_string_then_sleep_probe_is_detected` | passed | passed | passed | passed | same |
| `tests/test_mutable_sql_detector.py::TestHashStripIsStringLiteralAware::test_hash_in_backtick_identifier_then_get_lock_is_detected` | passed | passed | passed | passed | same |
| `tests/test_mutable_sql_detector.py::TestHashStripIsStringLiteralAware::test_hash_in_string_then_union_select_is_detected` | passed | passed | passed | passed | same |
| `tests/test_mutable_sql_detector.py::TestHashStripIsStringLiteralAware::test_backslash_escaped_quote_then_hash_then_drop_is_detected` | passed | passed | passed | passed | same |
| `tests/test_mutable_sql_detector.py::TestHashStripIsStringLiteralAware::test_doubled_quote_then_hash_then_drop_is_detected` | passed | passed | passed | passed | same |
| `tests/test_mutable_sql_detector.py::TestHashStripIsStringLiteralAware::test_double_quoted_string_with_hash_then_delete_is_detected` | passed | passed | passed | passed | same |
| `tests/test_mutable_sql_detector.py::TestHashStripIsStringLiteralAware::test_multiple_hash_comment_lines_then_verb_is_detected` | passed | passed | passed | passed | same |
| `tests/test_mutable_sql_detector.py::TestHashStripIsStringLiteralAware::test_hashtag_string_is_allowed` | passed | passed | passed | passed | same |
| `tests/test_mutable_sql_detector.py::TestHashStripIsStringLiteralAware::test_hex_color_string_is_allowed` | passed | passed | passed | passed | same |
| `tests/test_mutable_sql_detector.py::TestHashStripIsStringLiteralAware::test_multiple_hash_strings_are_allowed` | passed | passed | passed | passed | same |
| `tests/test_mutable_sql_detector.py::TestHashStripIsStringLiteralAware::test_backtick_hash_identifiers_are_allowed` | passed | passed | passed | passed | same |
| `tests/test_mutable_sql_detector.py::TestHashStripIsStringLiteralAware::test_doubled_quote_hash_string_is_allowed` | passed | passed | passed | passed | same |
| `tests/test_mutable_sql_detector.py::TestHashStripIsStringLiteralAware::test_trailing_hash_comment_after_read_is_allowed` | passed | passed | passed | passed | same |
| `tests/test_mutable_sql_detector.py::TestHashStripIsStringLiteralAware::test_fully_commented_line_is_inert_but_next_line_is_not` | passed | passed | passed | passed | same |
| `tests/test_mutable_sql_detector.py::TestWhitespaceSeparatorBypass::test_multiword_keyword_blocks_under_any_whitespace[load_data_one_space]` | passed | passed | passed | passed | same |
| `tests/test_mutable_sql_detector.py::TestWhitespaceSeparatorBypass::test_multiword_keyword_blocks_under_any_whitespace[load_data_comment]` | passed | passed | passed | passed | same |
| `tests/test_mutable_sql_detector.py::TestWhitespaceSeparatorBypass::test_multiword_keyword_blocks_under_any_whitespace[load_data_two_spaces]` | passed | passed | passed | passed | same |
| `tests/test_mutable_sql_detector.py::TestWhitespaceSeparatorBypass::test_multiword_keyword_blocks_under_any_whitespace[load_data_tab]` | passed | passed | passed | passed | same |
| `tests/test_mutable_sql_detector.py::TestWhitespaceSeparatorBypass::test_multiword_keyword_blocks_under_any_whitespace[load_data_newline]` | passed | passed | passed | passed | same |
| `tests/test_mutable_sql_detector.py::TestWhitespaceSeparatorBypass::test_multiword_keyword_blocks_under_any_whitespace[load_xml_two_spaces]` | passed | passed | passed | passed | same |
| `tests/test_mutable_sql_detector.py::TestWhitespaceSeparatorBypass::test_multiword_keyword_blocks_under_any_whitespace[replace_into_two_spaces]` | passed | passed | passed | passed | same |
| `tests/test_mutable_sql_detector.py::TestWhitespaceSeparatorBypass::test_multiword_keyword_blocks_under_any_whitespace[load_data_line_comment]` | passed | passed | passed | passed | same |
| `tests/test_mutable_sql_detector.py::TestWhitespaceSeparatorBypass::test_multiword_keyword_blocks_under_any_whitespace[load_data_hash_comment]` | passed | passed | passed | passed | same |
| `tests/test_mutable_sql_detector.py::TestWhitespaceSeparatorBypass::test_multiword_keyword_blocks_under_any_whitespace[load_index_two_spaces]` | passed | passed | passed | passed | same |
| `tests/test_mutable_sql_detector.py::TestWhitespaceSeparatorBypass::test_words_as_separate_identifiers_are_not_blocked` | passed | passed | passed | passed | same |
| `tests/test_mutable_sql_detector.py::TestWhitespaceSeparatorBypass::test_keyword_only_in_comment_text_is_not_blocked` | passed | passed | passed | passed | same |
