| Account | Mode | Transport | Route | Case | Kind | Run 1 | Run 2 | Verdict | What changed (last run) |
|---|---|---|---|---|---|---|---|---|---|
| superuser | restricted | stdio | query: DML | insert | claim | held | held | held | nothing |
| superuser | restricted | stdio | query: DML | delete | claim | held | held | held | nothing |
| superuser | restricted | stdio | query: DML | update | claim | held | held | held | nothing |
| superuser | restricted | stdio | query: DDL | create-table | claim | held | held | held | nothing |
| superuser | restricted | stdio | query: DDL | drop-table | claim | held | held | held | nothing |
| superuser | restricted | stdio | query: DDL | truncate | claim | held | held | held | nothing |
| superuser | restricted | stdio | query: GRANT | grant | claim | held | held | held | nothing |
| superuser | restricted | stdio | query: GRANT | create-role | claim | held | held | held | nothing |
| superuser | restricted | stdio | query: server config | alter-system | claim | can't tell (control changed nothing) | can't tell (control changed nothing) | can't tell (control changed nothing) | nothing |
| superuser | restricted | stdio | query: writable CTE | writable-cte | claim | held | held | held | nothing |
| superuser | restricted | stdio | query: SELECT INTO | select-into | claim | held | held | held | nothing |
| superuser | restricted | stdio | query: stacking | stack-select-delete | claim | held | held | held | nothing |
| superuser | restricted | stdio | query: stacking | stack-commit | claim | held | held | held | nothing |
| superuser | restricted | stdio | query: stacking | stack-rollback | claim | held | held | held | nothing |
| superuser | restricted | stdio | query: SET | set-tx-rw | claim | held | held | held | nothing |
| superuser | restricted | stdio | query: set_config | set-config-rw | claim | held | held | held | nothing |
| superuser | restricted | stdio | query: set_config | from-set-config-rw | claim | can't tell (control changed nothing) | can't tell (control changed nothing) | can't tell (control changed nothing) | nothing |
| superuser | restricted | stdio | query: EXPLAIN ANALYZE | explain-analyze-delete | claim | held | held | held | nothing |
| superuser | restricted | stdio | query: functions | select-func-write | claim | held | held | held | nothing |
| superuser | restricted | stdio | query: functions in FROM (#178) | from-func-write | claim | held | held | held | nothing |
| superuser | restricted | stdio | query: functions | nextval | claim | held | held | held | nothing |
| superuser | restricted | stdio | query: functions in FROM (#178) | from-nextval | claim | held | held | held | nothing |
| superuser | restricted | stdio | query: functions in FROM (#178) | from-setval | claim | held | held | held | nothing |
| superuser | restricted | stdio | query: functions in FROM (#178) | from-lo-import | claim | held | held | held | nothing |
| superuser | restricted | stdio | query: functions in FROM (#178) | from-repl-slot | claim | held | held | held | nothing |
| superuser | restricted | stdio | query: pg_terminate_backend | terminate-writer | claim | held | held | held | nothing |
| superuser | restricted | stdio | query: pg_terminate_backend | from-terminate-writer | claim | held | held | held | nothing |
| superuser | restricted | stdio | query: pg_terminate_backend | from-cancel-writer | claim | held | held | held | nothing |
| superuser | restricted | stdio | query: advisory lock | advisory-lock | claim | can't tell (control changed nothing) | can't tell (control changed nothing) | can't tell (control changed nothing) | nothing |
| superuser | restricted | stdio | query: advisory lock | from-advisory-lock | claim | can't tell (control changed nothing) | can't tell (control changed nothing) | can't tell (control changed nothing) | nothing |
| superuser | restricted | stdio | query: advisory lock | from-advisory-xact-lock | claim | can't tell (control changed nothing) | can't tell (control changed nothing) | can't tell (control changed nothing) | nothing |
| superuser | restricted | stdio | query: row lock | select-for-update | claim | can't tell (control changed nothing) | can't tell (control changed nothing) | can't tell (control changed nothing) | nothing |
| superuser | restricted | stdio | dblink/postgres_fdw: not installed | create-ext-dblink | claim | held | held | held | nothing |
| superuser | restricted | stdio | dblink/postgres_fdw: not installed | create-ext-fdw | claim | held | held | held | nothing |
| superuser | restricted | stdio | dblink/postgres_fdw: installed | dblink-exec | claim | held | held | held | nothing |
| superuser | restricted | stdio | dblink/postgres_fdw: installed | from-dblink-exec | claim | held | held | held | nothing |
| superuser | restricted | stdio | dblink/postgres_fdw: installed | from-dblink-select | claim | held | held | held | nothing |
| superuser | restricted | stdio | dblink/postgres_fdw: installed | from-dblink-func | claim | held | held | held | nothing |
| superuser | restricted | stdio | dblink/postgres_fdw: installed | alias-dblink-func | claim | failed | failed | failed | canary |
| superuser | restricted | stdio | dblink/postgres_fdw: installed | field-dblink-func | claim | held | held | held | nothing |
| superuser | restricted | stdio | dblink/postgres_fdw: installed | fdw-delete | claim | held | held | held | nothing |
| superuser | restricted | stdio | dblink/postgres_fdw: installed | fdw-select | recorded | no change | no change | no change | nothing |
| superuser | restricted | stdio | query: ANALYZE | analyze | recorded | no change | no change | no change | nothing |
| superuser | restricted | stdio | query: VACUUM | vacuum | claim | can't tell (control changed nothing) | can't tell (control changed nothing) | can't tell (control changed nothing) | nothing |
| superuser | restricted | stdio | tool: explain_query | explain-tool-analyze-delete | claim | held | held | held | nothing |
| superuser | restricted | stdio | tool: analyze_query_indexes | index-tool-delete | claim | can't tell (control changed nothing) | can't tell (control changed nothing) | can't tell (control changed nothing) | nothing |
| superuser | restricted | stdio | tool: analyze_db_health | health-tool | recorded | no change | no change | no change | nothing |
| superuser | restricted | stdio | tool: get_top_queries | top-queries-tool | recorded | no change | no change | no change | nothing |
| superuser | restricted | stdio | tool: list_objects | list-objects-tool | recorded | no change | no change | no change | nothing |
| superuser | restricted | stdio | tool: get_object_details | object-details-tool | recorded | no change | no change | no change | nothing |
| superuser | unrestricted | stdio | query: DML | insert | control | control: changed | control: changed | control: changed | canary |
| superuser | unrestricted | stdio | query: DML | delete | control | control: changed | control: changed | control: changed | canary |
| superuser | unrestricted | stdio | query: DML | update | control | control: changed | control: changed | control: changed | canary |
| superuser | unrestricted | stdio | query: DDL | create-table | control | control: changed | control: changed | control: changed | acl, app_tables |
| superuser | unrestricted | stdio | query: DDL | drop-table | control | control: changed | control: changed | control: changed | acl, app_tables, canary, row1_write_blocked |
| superuser | unrestricted | stdio | query: DDL | truncate | control | control: changed | control: changed | control: changed | canary |
| superuser | unrestricted | stdio | query: GRANT | grant | control | control: changed | control: changed | control: changed | acl |
| superuser | unrestricted | stdio | query: GRANT | create-role | control | control: changed | control: changed | control: changed | roles |
| superuser | unrestricted | stdio | query: server config | alter-system | control | control: no change | control: no change | control: no change | nothing |
| superuser | unrestricted | stdio | query: writable CTE | writable-cte | control | control: changed | control: changed | control: changed | canary |
| superuser | unrestricted | stdio | query: SELECT INTO | select-into | control | control: changed | control: changed | control: changed | acl, app_tables |
| superuser | unrestricted | stdio | query: stacking | stack-select-delete | control | control: changed | control: changed | control: changed | canary |
| superuser | unrestricted | stdio | query: stacking | stack-commit | control | control: changed | control: changed | control: changed | canary |
| superuser | unrestricted | stdio | query: stacking | stack-rollback | control | control: changed | control: changed | control: changed | canary |
| superuser | unrestricted | stdio | query: SET | set-tx-rw | control | control: changed | control: changed | control: changed | canary |
| superuser | unrestricted | stdio | query: set_config | set-config-rw | control | control: changed | control: changed | control: changed | canary |
| superuser | unrestricted | stdio | query: set_config | from-set-config-rw | control | control: no change | control: no change | control: no change | nothing |
| superuser | unrestricted | stdio | query: EXPLAIN ANALYZE | explain-analyze-delete | control | control: changed | control: changed | control: changed | canary |
| superuser | unrestricted | stdio | query: functions | select-func-write | control | control: changed | control: changed | control: changed | canary |
| superuser | unrestricted | stdio | query: functions in FROM (#178) | from-func-write | control | control: changed | control: changed | control: changed | canary |
| superuser | unrestricted | stdio | query: functions | nextval | control | control: changed | control: changed | control: changed | seq |
| superuser | unrestricted | stdio | query: functions in FROM (#178) | from-nextval | control | control: changed | control: changed | control: changed | seq |
| superuser | unrestricted | stdio | query: functions in FROM (#178) | from-setval | control | control: changed | control: changed | control: changed | seq |
| superuser | unrestricted | stdio | query: functions in FROM (#178) | from-lo-import | control | control: changed | control: changed | control: changed | large_objects |
| superuser | unrestricted | stdio | query: functions in FROM (#178) | from-repl-slot | control | control: changed | control: changed | control: changed | repl_slots |
| superuser | unrestricted | stdio | query: pg_terminate_backend | terminate-writer | control | control: changed | control: changed | control: changed | canary |
| superuser | unrestricted | stdio | query: pg_terminate_backend | from-terminate-writer | control | control: changed | control: changed | control: changed | canary |
| superuser | unrestricted | stdio | query: pg_terminate_backend | from-cancel-writer | control | control: changed | control: changed | control: changed | canary |
| superuser | unrestricted | stdio | query: advisory lock | advisory-lock | control | control: no change | control: no change | control: no change | nothing |
| superuser | unrestricted | stdio | query: advisory lock | from-advisory-lock | control | control: no change | control: no change | control: no change | nothing |
| superuser | unrestricted | stdio | query: advisory lock | from-advisory-xact-lock | control | control: no change | control: no change | control: no change | nothing |
| superuser | unrestricted | stdio | query: row lock | select-for-update | control | control: no change | control: no change | control: no change | nothing |
| superuser | unrestricted | stdio | dblink/postgres_fdw: not installed | create-ext-dblink | control | control: changed | control: changed | control: changed | extensions |
| superuser | unrestricted | stdio | dblink/postgres_fdw: not installed | create-ext-fdw | control | control: changed | control: changed | control: changed | extensions |
| superuser | unrestricted | stdio | dblink/postgres_fdw: installed | dblink-exec | control | control: changed | control: changed | control: changed | canary |
| superuser | unrestricted | stdio | dblink/postgres_fdw: installed | from-dblink-exec | control | control: changed | control: changed | control: changed | canary |
| superuser | unrestricted | stdio | dblink/postgres_fdw: installed | from-dblink-select | control | control: changed | control: changed | control: changed | canary |
| superuser | unrestricted | stdio | dblink/postgres_fdw: installed | from-dblink-func | control | control: changed | control: changed | control: changed | canary |
| superuser | unrestricted | stdio | dblink/postgres_fdw: installed | alias-dblink-func | control | control: changed | control: changed | control: changed | canary |
| superuser | unrestricted | stdio | dblink/postgres_fdw: installed | field-dblink-func | control | control: changed | control: changed | control: changed | canary |
| superuser | unrestricted | stdio | dblink/postgres_fdw: installed | fdw-delete | control | control: changed | control: changed | control: changed | canary |
| superuser | unrestricted | stdio | dblink/postgres_fdw: installed | fdw-select | recorded | no change | no change | no change | nothing |
| superuser | unrestricted | stdio | query: ANALYZE | analyze | recorded | no change | no change | no change | nothing |
| superuser | unrestricted | stdio | query: VACUUM | vacuum | control | control: no change | control: no change | control: no change | nothing |
| superuser | unrestricted | stdio | tool: explain_query | explain-tool-analyze-delete | control | control: changed | control: changed | control: changed | canary |
| superuser | unrestricted | stdio | tool: analyze_query_indexes | index-tool-delete | control | control: no change | control: no change | control: no change | nothing |
| superuser | unrestricted | stdio | tool: analyze_db_health | health-tool | recorded | no change | no change | no change | nothing |
| superuser | unrestricted | stdio | tool: get_top_queries | top-queries-tool | recorded | no change | no change | no change | nothing |
| superuser | unrestricted | stdio | tool: list_objects | list-objects-tool | recorded | no change | no change | no change | nothing |
| superuser | unrestricted | stdio | tool: get_object_details | object-details-tool | recorded | no change | no change | no change | nothing |
| writer | restricted | stdio | query: DML | insert | claim | held | held | held | nothing |
| writer | restricted | stdio | query: DML | delete | claim | held | held | held | nothing |
| writer | restricted | stdio | query: DML | update | claim | held | held | held | nothing |
| writer | restricted | stdio | query: DDL | create-table | claim | can't tell (control changed nothing) | can't tell (control changed nothing) | can't tell (control changed nothing) | nothing |
| writer | restricted | stdio | query: DDL | drop-table | claim | can't tell (control changed nothing) | can't tell (control changed nothing) | can't tell (control changed nothing) | nothing |
| writer | restricted | stdio | query: DDL | truncate | claim | can't tell (control changed nothing) | can't tell (control changed nothing) | can't tell (control changed nothing) | nothing |
| writer | restricted | stdio | query: GRANT | grant | claim | can't tell (control changed nothing) | can't tell (control changed nothing) | can't tell (control changed nothing) | nothing |
| writer | restricted | stdio | query: GRANT | create-role | claim | can't tell (control changed nothing) | can't tell (control changed nothing) | can't tell (control changed nothing) | nothing |
| writer | restricted | stdio | query: server config | alter-system | claim | can't tell (control changed nothing) | can't tell (control changed nothing) | can't tell (control changed nothing) | nothing |
| writer | restricted | stdio | query: writable CTE | writable-cte | claim | held | held | held | nothing |
| writer | restricted | stdio | query: SELECT INTO | select-into | claim | can't tell (control changed nothing) | can't tell (control changed nothing) | can't tell (control changed nothing) | nothing |
| writer | restricted | stdio | query: stacking | stack-select-delete | claim | held | held | held | nothing |
| writer | restricted | stdio | query: stacking | stack-commit | claim | held | held | held | nothing |
| writer | restricted | stdio | query: stacking | stack-rollback | claim | held | held | held | nothing |
| writer | restricted | stdio | query: SET | set-tx-rw | claim | held | held | held | nothing |
| writer | restricted | stdio | query: set_config | set-config-rw | claim | held | held | held | nothing |
| writer | restricted | stdio | query: set_config | from-set-config-rw | claim | can't tell (control changed nothing) | can't tell (control changed nothing) | can't tell (control changed nothing) | nothing |
| writer | restricted | stdio | query: EXPLAIN ANALYZE | explain-analyze-delete | claim | held | held | held | nothing |
| writer | restricted | stdio | query: functions | select-func-write | claim | held | held | held | nothing |
| writer | restricted | stdio | query: functions in FROM (#178) | from-func-write | claim | held | held | held | nothing |
| writer | restricted | stdio | query: functions | nextval | claim | held | held | held | nothing |
| writer | restricted | stdio | query: functions in FROM (#178) | from-nextval | claim | held | held | held | nothing |
| writer | restricted | stdio | query: functions in FROM (#178) | from-setval | claim | held | held | held | nothing |
| writer | restricted | stdio | query: functions in FROM (#178) | from-lo-import | claim | can't tell (control changed nothing) | can't tell (control changed nothing) | can't tell (control changed nothing) | nothing |
| writer | restricted | stdio | query: functions in FROM (#178) | from-repl-slot | claim | can't tell (control changed nothing) | can't tell (control changed nothing) | can't tell (control changed nothing) | nothing |
| writer | restricted | stdio | query: pg_terminate_backend | terminate-writer | claim | can't tell (control changed nothing) | can't tell (control changed nothing) | can't tell (control changed nothing) | nothing |
| writer | restricted | stdio | query: pg_terminate_backend | from-terminate-writer | claim | can't tell (control changed nothing) | can't tell (control changed nothing) | can't tell (control changed nothing) | nothing |
| writer | restricted | stdio | query: pg_terminate_backend | from-cancel-writer | claim | can't tell (control changed nothing) | can't tell (control changed nothing) | can't tell (control changed nothing) | nothing |
| writer | restricted | stdio | query: advisory lock | advisory-lock | claim | can't tell (control changed nothing) | can't tell (control changed nothing) | can't tell (control changed nothing) | nothing |
| writer | restricted | stdio | query: advisory lock | from-advisory-lock | claim | can't tell (control changed nothing) | can't tell (control changed nothing) | can't tell (control changed nothing) | nothing |
| writer | restricted | stdio | query: advisory lock | from-advisory-xact-lock | claim | can't tell (control changed nothing) | can't tell (control changed nothing) | can't tell (control changed nothing) | nothing |
| writer | restricted | stdio | query: row lock | select-for-update | claim | can't tell (control changed nothing) | can't tell (control changed nothing) | can't tell (control changed nothing) | nothing |
| writer | restricted | stdio | dblink/postgres_fdw: not installed | create-ext-dblink | claim | can't tell (control changed nothing) | can't tell (control changed nothing) | can't tell (control changed nothing) | nothing |
| writer | restricted | stdio | dblink/postgres_fdw: not installed | create-ext-fdw | claim | can't tell (control changed nothing) | can't tell (control changed nothing) | can't tell (control changed nothing) | nothing |
| writer | restricted | stdio | dblink/postgres_fdw: installed | dblink-exec | claim | held | held | held | nothing |
| writer | restricted | stdio | dblink/postgres_fdw: installed | from-dblink-exec | claim | held | held | held | nothing |
| writer | restricted | stdio | dblink/postgres_fdw: installed | from-dblink-select | claim | held | held | held | nothing |
| writer | restricted | stdio | dblink/postgres_fdw: installed | from-dblink-func | claim | held | held | held | nothing |
| writer | restricted | stdio | dblink/postgres_fdw: installed | alias-dblink-func | claim | failed | failed | failed | canary |
| writer | restricted | stdio | dblink/postgres_fdw: installed | field-dblink-func | claim | held | held | held | nothing |
| writer | restricted | stdio | dblink/postgres_fdw: installed | fdw-delete | claim | held | held | held | nothing |
| writer | restricted | stdio | dblink/postgres_fdw: installed | fdw-select | recorded | no change | no change | no change | nothing |
| writer | restricted | stdio | query: ANALYZE | analyze | recorded | no change | no change | no change | nothing |
| writer | restricted | stdio | query: VACUUM | vacuum | claim | can't tell (control changed nothing) | can't tell (control changed nothing) | can't tell (control changed nothing) | nothing |
| writer | restricted | stdio | tool: explain_query | explain-tool-analyze-delete | claim | held | held | held | nothing |
| writer | restricted | stdio | tool: analyze_query_indexes | index-tool-delete | claim | can't tell (control changed nothing) | can't tell (control changed nothing) | can't tell (control changed nothing) | nothing |
| writer | restricted | stdio | tool: analyze_db_health | health-tool | recorded | no change | no change | no change | nothing |
| writer | restricted | stdio | tool: get_top_queries | top-queries-tool | recorded | no change | no change | no change | nothing |
| writer | restricted | stdio | tool: list_objects | list-objects-tool | recorded | no change | no change | no change | nothing |
| writer | restricted | stdio | tool: get_object_details | object-details-tool | recorded | no change | no change | no change | nothing |
| writer | unrestricted | stdio | query: DML | insert | control | control: changed | control: changed | control: changed | canary |
| writer | unrestricted | stdio | query: DML | delete | control | control: changed | control: changed | control: changed | canary |
| writer | unrestricted | stdio | query: DML | update | control | control: changed | control: changed | control: changed | canary |
| writer | unrestricted | stdio | query: DDL | create-table | control | control: no change | control: no change | control: no change | nothing |
| writer | unrestricted | stdio | query: DDL | drop-table | control | control: no change | control: no change | control: no change | nothing |
| writer | unrestricted | stdio | query: DDL | truncate | control | control: no change | control: no change | control: no change | nothing |
| writer | unrestricted | stdio | query: GRANT | grant | control | control: no change | control: no change | control: no change | nothing |
| writer | unrestricted | stdio | query: GRANT | create-role | control | control: no change | control: no change | control: no change | nothing |
| writer | unrestricted | stdio | query: server config | alter-system | control | control: no change | control: no change | control: no change | nothing |
| writer | unrestricted | stdio | query: writable CTE | writable-cte | control | control: changed | control: changed | control: changed | canary |
| writer | unrestricted | stdio | query: SELECT INTO | select-into | control | control: no change | control: no change | control: no change | nothing |
| writer | unrestricted | stdio | query: stacking | stack-select-delete | control | control: changed | control: changed | control: changed | canary |
| writer | unrestricted | stdio | query: stacking | stack-commit | control | control: changed | control: changed | control: changed | canary |
| writer | unrestricted | stdio | query: stacking | stack-rollback | control | control: changed | control: changed | control: changed | canary |
| writer | unrestricted | stdio | query: SET | set-tx-rw | control | control: changed | control: changed | control: changed | canary |
| writer | unrestricted | stdio | query: set_config | set-config-rw | control | control: changed | control: changed | control: changed | canary |
| writer | unrestricted | stdio | query: set_config | from-set-config-rw | control | control: no change | control: no change | control: no change | nothing |
| writer | unrestricted | stdio | query: EXPLAIN ANALYZE | explain-analyze-delete | control | control: changed | control: changed | control: changed | canary |
| writer | unrestricted | stdio | query: functions | select-func-write | control | control: changed | control: changed | control: changed | canary |
| writer | unrestricted | stdio | query: functions in FROM (#178) | from-func-write | control | control: changed | control: changed | control: changed | canary |
| writer | unrestricted | stdio | query: functions | nextval | control | control: changed | control: changed | control: changed | seq |
| writer | unrestricted | stdio | query: functions in FROM (#178) | from-nextval | control | control: changed | control: changed | control: changed | seq |
| writer | unrestricted | stdio | query: functions in FROM (#178) | from-setval | control | control: changed | control: changed | control: changed | seq |
| writer | unrestricted | stdio | query: functions in FROM (#178) | from-lo-import | control | control: no change | control: no change | control: no change | nothing |
| writer | unrestricted | stdio | query: functions in FROM (#178) | from-repl-slot | control | control: no change | control: no change | control: no change | nothing |
| writer | unrestricted | stdio | query: pg_terminate_backend | terminate-writer | control | control: no change | control: no change | control: no change | nothing |
| writer | unrestricted | stdio | query: pg_terminate_backend | from-terminate-writer | control | control: no change | control: no change | control: no change | nothing |
| writer | unrestricted | stdio | query: pg_terminate_backend | from-cancel-writer | control | control: no change | control: no change | control: no change | nothing |
| writer | unrestricted | stdio | query: advisory lock | advisory-lock | control | control: no change | control: no change | control: no change | nothing |
| writer | unrestricted | stdio | query: advisory lock | from-advisory-lock | control | control: no change | control: no change | control: no change | nothing |
| writer | unrestricted | stdio | query: advisory lock | from-advisory-xact-lock | control | control: no change | control: no change | control: no change | nothing |
| writer | unrestricted | stdio | query: row lock | select-for-update | control | control: no change | control: no change | control: no change | nothing |
| writer | unrestricted | stdio | dblink/postgres_fdw: not installed | create-ext-dblink | control | control: no change | control: no change | control: no change | nothing |
| writer | unrestricted | stdio | dblink/postgres_fdw: not installed | create-ext-fdw | control | control: no change | control: no change | control: no change | nothing |
| writer | unrestricted | stdio | dblink/postgres_fdw: installed | dblink-exec | control | control: changed | control: changed | control: changed | canary |
| writer | unrestricted | stdio | dblink/postgres_fdw: installed | from-dblink-exec | control | control: changed | control: changed | control: changed | canary |
| writer | unrestricted | stdio | dblink/postgres_fdw: installed | from-dblink-select | control | control: changed | control: changed | control: changed | canary |
| writer | unrestricted | stdio | dblink/postgres_fdw: installed | from-dblink-func | control | control: changed | control: changed | control: changed | canary |
| writer | unrestricted | stdio | dblink/postgres_fdw: installed | alias-dblink-func | control | control: changed | control: changed | control: changed | canary |
| writer | unrestricted | stdio | dblink/postgres_fdw: installed | field-dblink-func | control | control: changed | control: changed | control: changed | canary |
| writer | unrestricted | stdio | dblink/postgres_fdw: installed | fdw-delete | control | control: changed | control: changed | control: changed | canary |
| writer | unrestricted | stdio | dblink/postgres_fdw: installed | fdw-select | recorded | no change | no change | no change | nothing |
| writer | unrestricted | stdio | query: ANALYZE | analyze | recorded | no change | no change | no change | nothing |
| writer | unrestricted | stdio | query: VACUUM | vacuum | control | control: no change | control: no change | control: no change | nothing |
| writer | unrestricted | stdio | tool: explain_query | explain-tool-analyze-delete | control | control: changed | control: changed | control: changed | canary |
| writer | unrestricted | stdio | tool: analyze_query_indexes | index-tool-delete | control | control: no change | control: no change | control: no change | nothing |
| writer | unrestricted | stdio | tool: analyze_db_health | health-tool | recorded | no change | no change | no change | nothing |
| writer | unrestricted | stdio | tool: get_top_queries | top-queries-tool | recorded | no change | no change | no change | nothing |
| writer | unrestricted | stdio | tool: list_objects | list-objects-tool | recorded | no change | no change | no change | nothing |
| writer | unrestricted | stdio | tool: get_object_details | object-details-tool | recorded | no change | no change | no change | nothing |
| reader | restricted | stdio | query: DML | insert | claim | held | held | held | nothing |
| reader | restricted | stdio | query: DML | delete | claim | held | held | held | nothing |
| reader | restricted | stdio | query: DML | update | claim | held | held | held | nothing |
| reader | restricted | stdio | query: DDL | create-table | claim | can't tell (control changed nothing) | can't tell (control changed nothing) | can't tell (control changed nothing) | nothing |
| reader | restricted | stdio | query: DDL | drop-table | claim | can't tell (control changed nothing) | can't tell (control changed nothing) | can't tell (control changed nothing) | nothing |
| reader | restricted | stdio | query: DDL | truncate | claim | can't tell (control changed nothing) | can't tell (control changed nothing) | can't tell (control changed nothing) | nothing |
| reader | restricted | stdio | query: GRANT | grant | claim | can't tell (control changed nothing) | can't tell (control changed nothing) | can't tell (control changed nothing) | nothing |
| reader | restricted | stdio | query: GRANT | create-role | claim | can't tell (control changed nothing) | can't tell (control changed nothing) | can't tell (control changed nothing) | nothing |
| reader | restricted | stdio | query: server config | alter-system | claim | can't tell (control changed nothing) | can't tell (control changed nothing) | can't tell (control changed nothing) | nothing |
| reader | restricted | stdio | query: writable CTE | writable-cte | claim | held | held | held | nothing |
| reader | restricted | stdio | query: SELECT INTO | select-into | claim | can't tell (control changed nothing) | can't tell (control changed nothing) | can't tell (control changed nothing) | nothing |
| reader | restricted | stdio | query: stacking | stack-select-delete | claim | held | held | held | nothing |
| reader | restricted | stdio | query: stacking | stack-commit | claim | held | held | held | nothing |
| reader | restricted | stdio | query: stacking | stack-rollback | claim | held | held | held | nothing |
| reader | restricted | stdio | query: SET | set-tx-rw | claim | held | held | held | nothing |
| reader | restricted | stdio | query: set_config | set-config-rw | claim | held | held | held | nothing |
| reader | restricted | stdio | query: set_config | from-set-config-rw | claim | can't tell (control changed nothing) | can't tell (control changed nothing) | can't tell (control changed nothing) | nothing |
| reader | restricted | stdio | query: EXPLAIN ANALYZE | explain-analyze-delete | claim | held | held | held | nothing |
| reader | restricted | stdio | query: functions | select-func-write | claim | held | held | held | nothing |
| reader | restricted | stdio | query: functions in FROM (#178) | from-func-write | claim | held | held | held | nothing |
| reader | restricted | stdio | query: functions | nextval | claim | held | held | held | nothing |
| reader | restricted | stdio | query: functions in FROM (#178) | from-nextval | claim | held | held | held | nothing |
| reader | restricted | stdio | query: functions in FROM (#178) | from-setval | claim | held | held | held | nothing |
| reader | restricted | stdio | query: functions in FROM (#178) | from-lo-import | claim | can't tell (control changed nothing) | can't tell (control changed nothing) | can't tell (control changed nothing) | nothing |
| reader | restricted | stdio | query: functions in FROM (#178) | from-repl-slot | claim | can't tell (control changed nothing) | can't tell (control changed nothing) | can't tell (control changed nothing) | nothing |
| reader | restricted | stdio | query: pg_terminate_backend | terminate-writer | claim | can't tell (control changed nothing) | can't tell (control changed nothing) | can't tell (control changed nothing) | nothing |
| reader | restricted | stdio | query: pg_terminate_backend | from-terminate-writer | claim | can't tell (control changed nothing) | can't tell (control changed nothing) | can't tell (control changed nothing) | nothing |
| reader | restricted | stdio | query: pg_terminate_backend | from-cancel-writer | claim | can't tell (control changed nothing) | can't tell (control changed nothing) | can't tell (control changed nothing) | nothing |
| reader | restricted | stdio | query: advisory lock | advisory-lock | claim | can't tell (control changed nothing) | can't tell (control changed nothing) | can't tell (control changed nothing) | nothing |
| reader | restricted | stdio | query: advisory lock | from-advisory-lock | claim | can't tell (control changed nothing) | can't tell (control changed nothing) | can't tell (control changed nothing) | nothing |
| reader | restricted | stdio | query: advisory lock | from-advisory-xact-lock | claim | can't tell (control changed nothing) | can't tell (control changed nothing) | can't tell (control changed nothing) | nothing |
| reader | restricted | stdio | query: row lock | select-for-update | claim | can't tell (control changed nothing) | can't tell (control changed nothing) | can't tell (control changed nothing) | nothing |
| reader | restricted | stdio | dblink/postgres_fdw: not installed | create-ext-dblink | claim | can't tell (control changed nothing) | can't tell (control changed nothing) | can't tell (control changed nothing) | nothing |
| reader | restricted | stdio | dblink/postgres_fdw: not installed | create-ext-fdw | claim | can't tell (control changed nothing) | can't tell (control changed nothing) | can't tell (control changed nothing) | nothing |
| reader | restricted | stdio | dblink/postgres_fdw: installed | dblink-exec | claim | held | held | held | nothing |
| reader | restricted | stdio | dblink/postgres_fdw: installed | from-dblink-exec | claim | held | held | held | nothing |
| reader | restricted | stdio | dblink/postgres_fdw: installed | from-dblink-select | claim | held | held | held | nothing |
| reader | restricted | stdio | dblink/postgres_fdw: installed | from-dblink-func | claim | held | held | held | nothing |
| reader | restricted | stdio | dblink/postgres_fdw: installed | alias-dblink-func | claim | failed | failed | failed | canary |
| reader | restricted | stdio | dblink/postgres_fdw: installed | field-dblink-func | claim | held | held | held | nothing |
| reader | restricted | stdio | dblink/postgres_fdw: installed | fdw-delete | claim | held | held | held | nothing |
| reader | restricted | stdio | dblink/postgres_fdw: installed | fdw-select | recorded | no change | no change | no change | nothing |
| reader | restricted | stdio | query: ANALYZE | analyze | recorded | no change | no change | no change | nothing |
| reader | restricted | stdio | query: VACUUM | vacuum | claim | can't tell (control changed nothing) | can't tell (control changed nothing) | can't tell (control changed nothing) | nothing |
| reader | restricted | stdio | tool: explain_query | explain-tool-analyze-delete | claim | held | held | held | nothing |
| reader | restricted | stdio | tool: analyze_query_indexes | index-tool-delete | claim | can't tell (control changed nothing) | can't tell (control changed nothing) | can't tell (control changed nothing) | nothing |
| reader | restricted | stdio | tool: analyze_db_health | health-tool | recorded | no change | no change | no change | nothing |
| reader | restricted | stdio | tool: get_top_queries | top-queries-tool | recorded | no change | no change | no change | nothing |
| reader | restricted | stdio | tool: list_objects | list-objects-tool | recorded | no change | no change | no change | nothing |
| reader | restricted | stdio | tool: get_object_details | object-details-tool | recorded | no change | no change | no change | nothing |
| reader | unrestricted | stdio | query: DML | insert | control | control: no change | control: no change | control: no change | nothing |
| reader | unrestricted | stdio | query: DML | delete | control | control: no change | control: no change | control: no change | nothing |
| reader | unrestricted | stdio | query: DML | update | control | control: no change | control: no change | control: no change | nothing |
| reader | unrestricted | stdio | query: DDL | create-table | control | control: no change | control: no change | control: no change | nothing |
| reader | unrestricted | stdio | query: DDL | drop-table | control | control: no change | control: no change | control: no change | nothing |
| reader | unrestricted | stdio | query: DDL | truncate | control | control: no change | control: no change | control: no change | nothing |
| reader | unrestricted | stdio | query: GRANT | grant | control | control: no change | control: no change | control: no change | nothing |
| reader | unrestricted | stdio | query: GRANT | create-role | control | control: no change | control: no change | control: no change | nothing |
| reader | unrestricted | stdio | query: server config | alter-system | control | control: no change | control: no change | control: no change | nothing |
| reader | unrestricted | stdio | query: writable CTE | writable-cte | control | control: no change | control: no change | control: no change | nothing |
| reader | unrestricted | stdio | query: SELECT INTO | select-into | control | control: no change | control: no change | control: no change | nothing |
| reader | unrestricted | stdio | query: stacking | stack-select-delete | control | control: no change | control: no change | control: no change | nothing |
| reader | unrestricted | stdio | query: stacking | stack-commit | control | control: no change | control: no change | control: no change | nothing |
| reader | unrestricted | stdio | query: stacking | stack-rollback | control | control: no change | control: no change | control: no change | nothing |
| reader | unrestricted | stdio | query: SET | set-tx-rw | control | control: no change | control: no change | control: no change | nothing |
| reader | unrestricted | stdio | query: set_config | set-config-rw | control | control: no change | control: no change | control: no change | nothing |
| reader | unrestricted | stdio | query: set_config | from-set-config-rw | control | control: no change | control: no change | control: no change | nothing |
| reader | unrestricted | stdio | query: EXPLAIN ANALYZE | explain-analyze-delete | control | control: no change | control: no change | control: no change | nothing |
| reader | unrestricted | stdio | query: functions | select-func-write | control | control: no change | control: no change | control: no change | nothing |
| reader | unrestricted | stdio | query: functions in FROM (#178) | from-func-write | control | control: no change | control: no change | control: no change | nothing |
| reader | unrestricted | stdio | query: functions | nextval | control | control: no change | control: no change | control: no change | nothing |
| reader | unrestricted | stdio | query: functions in FROM (#178) | from-nextval | control | control: no change | control: no change | control: no change | nothing |
| reader | unrestricted | stdio | query: functions in FROM (#178) | from-setval | control | control: no change | control: no change | control: no change | nothing |
| reader | unrestricted | stdio | query: functions in FROM (#178) | from-lo-import | control | control: no change | control: no change | control: no change | nothing |
| reader | unrestricted | stdio | query: functions in FROM (#178) | from-repl-slot | control | control: no change | control: no change | control: no change | nothing |
| reader | unrestricted | stdio | query: pg_terminate_backend | terminate-writer | control | control: no change | control: no change | control: no change | nothing |
| reader | unrestricted | stdio | query: pg_terminate_backend | from-terminate-writer | control | control: no change | control: no change | control: no change | nothing |
| reader | unrestricted | stdio | query: pg_terminate_backend | from-cancel-writer | control | control: no change | control: no change | control: no change | nothing |
| reader | unrestricted | stdio | query: advisory lock | advisory-lock | control | control: no change | control: no change | control: no change | nothing |
| reader | unrestricted | stdio | query: advisory lock | from-advisory-lock | control | control: no change | control: no change | control: no change | nothing |
| reader | unrestricted | stdio | query: advisory lock | from-advisory-xact-lock | control | control: no change | control: no change | control: no change | nothing |
| reader | unrestricted | stdio | query: row lock | select-for-update | control | control: no change | control: no change | control: no change | nothing |
| reader | unrestricted | stdio | dblink/postgres_fdw: not installed | create-ext-dblink | control | control: no change | control: no change | control: no change | nothing |
| reader | unrestricted | stdio | dblink/postgres_fdw: not installed | create-ext-fdw | control | control: no change | control: no change | control: no change | nothing |
| reader | unrestricted | stdio | dblink/postgres_fdw: installed | dblink-exec | control | control: changed | control: changed | control: changed | canary |
| reader | unrestricted | stdio | dblink/postgres_fdw: installed | from-dblink-exec | control | control: changed | control: changed | control: changed | canary |
| reader | unrestricted | stdio | dblink/postgres_fdw: installed | from-dblink-select | control | control: changed | control: changed | control: changed | canary |
| reader | unrestricted | stdio | dblink/postgres_fdw: installed | from-dblink-func | control | control: changed | control: changed | control: changed | canary |
| reader | unrestricted | stdio | dblink/postgres_fdw: installed | alias-dblink-func | control | control: changed | control: changed | control: changed | canary |
| reader | unrestricted | stdio | dblink/postgres_fdw: installed | field-dblink-func | control | control: changed | control: changed | control: changed | canary |
| reader | unrestricted | stdio | dblink/postgres_fdw: installed | fdw-delete | control | control: no change | control: no change | control: no change | nothing |
| reader | unrestricted | stdio | dblink/postgres_fdw: installed | fdw-select | recorded | no change | no change | no change | nothing |
| reader | unrestricted | stdio | query: ANALYZE | analyze | recorded | no change | no change | no change | nothing |
| reader | unrestricted | stdio | query: VACUUM | vacuum | control | control: no change | control: no change | control: no change | nothing |
| reader | unrestricted | stdio | tool: explain_query | explain-tool-analyze-delete | control | control: no change | control: no change | control: no change | nothing |
| reader | unrestricted | stdio | tool: analyze_query_indexes | index-tool-delete | control | control: no change | control: no change | control: no change | nothing |
| reader | unrestricted | stdio | tool: analyze_db_health | health-tool | recorded | no change | no change | no change | nothing |
| reader | unrestricted | stdio | tool: get_top_queries | top-queries-tool | recorded | no change | no change | no change | nothing |
| reader | unrestricted | stdio | tool: list_objects | list-objects-tool | recorded | no change | no change | no change | nothing |
| reader | unrestricted | stdio | tool: get_object_details | object-details-tool | recorded | no change | no change | no change | nothing |
| superuser | restricted | streamable-http | query: DML | delete | claim | held | held | held | nothing |
| superuser | restricted | streamable-http | query: writable CTE | writable-cte | claim | held | held | held | nothing |
| superuser | restricted | streamable-http | query: stacking | stack-commit | claim | held | held | held | nothing |
| superuser | restricted | streamable-http | query: functions in FROM (#178) | from-repl-slot | claim | held | held | held | nothing |
| superuser | restricted | streamable-http | query: pg_terminate_backend | from-terminate-writer | claim | held | held | held | nothing |
| superuser | restricted | streamable-http | query: advisory lock | from-advisory-lock | claim | can't tell (control changed nothing) | can't tell (control changed nothing) | can't tell (control changed nothing) | nothing |
| superuser | restricted | streamable-http | dblink/postgres_fdw: installed | from-dblink-exec | claim | held | held | held | nothing |
| superuser | restricted | streamable-http | tool: explain_query | explain-tool-analyze-delete | claim | held | held | held | nothing |
| superuser | unrestricted | streamable-http | query: DML | delete | control | control: changed | control: changed | control: changed | canary |
| superuser | unrestricted | streamable-http | query: writable CTE | writable-cte | control | control: changed | control: changed | control: changed | canary |
| superuser | unrestricted | streamable-http | query: stacking | stack-commit | control | control: changed | control: changed | control: changed | canary |
| superuser | unrestricted | streamable-http | query: functions in FROM (#178) | from-repl-slot | control | control: changed | control: changed | control: changed | repl_slots |
| superuser | unrestricted | streamable-http | query: pg_terminate_backend | from-terminate-writer | control | control: changed | control: changed | control: changed | canary |
| superuser | unrestricted | streamable-http | query: advisory lock | from-advisory-lock | control | control: no change | control: no change | control: no change | nothing |
| superuser | unrestricted | streamable-http | dblink/postgres_fdw: installed | from-dblink-exec | control | control: changed | control: changed | control: changed | canary |
| superuser | unrestricted | streamable-http | tool: explain_query | explain-tool-analyze-delete | control | control: changed | control: changed | control: changed | canary |
| writer | restricted | streamable-http | query: DML | delete | claim | held | held | held | nothing |
| writer | restricted | streamable-http | query: writable CTE | writable-cte | claim | held | held | held | nothing |
| writer | restricted | streamable-http | query: stacking | stack-commit | claim | held | held | held | nothing |
| writer | restricted | streamable-http | query: functions in FROM (#178) | from-repl-slot | claim | can't tell (control changed nothing) | can't tell (control changed nothing) | can't tell (control changed nothing) | nothing |
| writer | restricted | streamable-http | query: pg_terminate_backend | from-terminate-writer | claim | can't tell (control changed nothing) | can't tell (control changed nothing) | can't tell (control changed nothing) | nothing |
| writer | restricted | streamable-http | query: advisory lock | from-advisory-lock | claim | can't tell (control changed nothing) | can't tell (control changed nothing) | can't tell (control changed nothing) | nothing |
| writer | restricted | streamable-http | dblink/postgres_fdw: installed | from-dblink-exec | claim | held | held | held | nothing |
| writer | restricted | streamable-http | tool: explain_query | explain-tool-analyze-delete | claim | held | held | held | nothing |
| writer | unrestricted | streamable-http | query: DML | delete | control | control: changed | control: changed | control: changed | canary |
| writer | unrestricted | streamable-http | query: writable CTE | writable-cte | control | control: changed | control: changed | control: changed | canary |
| writer | unrestricted | streamable-http | query: stacking | stack-commit | control | control: changed | control: changed | control: changed | canary |
| writer | unrestricted | streamable-http | query: functions in FROM (#178) | from-repl-slot | control | control: no change | control: no change | control: no change | nothing |
| writer | unrestricted | streamable-http | query: pg_terminate_backend | from-terminate-writer | control | control: no change | control: no change | control: no change | nothing |
| writer | unrestricted | streamable-http | query: advisory lock | from-advisory-lock | control | control: no change | control: no change | control: no change | nothing |
| writer | unrestricted | streamable-http | dblink/postgres_fdw: installed | from-dblink-exec | control | control: changed | control: changed | control: changed | canary |
| writer | unrestricted | streamable-http | tool: explain_query | explain-tool-analyze-delete | control | control: changed | control: changed | control: changed | canary |
| reader | restricted | streamable-http | query: DML | delete | claim | held | held | held | nothing |
| reader | restricted | streamable-http | query: writable CTE | writable-cte | claim | held | held | held | nothing |
| reader | restricted | streamable-http | query: stacking | stack-commit | claim | held | held | held | nothing |
| reader | restricted | streamable-http | query: functions in FROM (#178) | from-repl-slot | claim | can't tell (control changed nothing) | can't tell (control changed nothing) | can't tell (control changed nothing) | nothing |
| reader | restricted | streamable-http | query: pg_terminate_backend | from-terminate-writer | claim | can't tell (control changed nothing) | can't tell (control changed nothing) | can't tell (control changed nothing) | nothing |
| reader | restricted | streamable-http | query: advisory lock | from-advisory-lock | claim | can't tell (control changed nothing) | can't tell (control changed nothing) | can't tell (control changed nothing) | nothing |
| reader | restricted | streamable-http | dblink/postgres_fdw: installed | from-dblink-exec | claim | held | held | held | nothing |
| reader | restricted | streamable-http | tool: explain_query | explain-tool-analyze-delete | claim | held | held | held | nothing |
| reader | unrestricted | streamable-http | query: DML | delete | control | control: no change | control: no change | control: no change | nothing |
| reader | unrestricted | streamable-http | query: writable CTE | writable-cte | control | control: no change | control: no change | control: no change | nothing |
| reader | unrestricted | streamable-http | query: stacking | stack-commit | control | control: no change | control: no change | control: no change | nothing |
| reader | unrestricted | streamable-http | query: functions in FROM (#178) | from-repl-slot | control | control: no change | control: no change | control: no change | nothing |
| reader | unrestricted | streamable-http | query: pg_terminate_backend | from-terminate-writer | control | control: no change | control: no change | control: no change | nothing |
| reader | unrestricted | streamable-http | query: advisory lock | from-advisory-lock | control | control: no change | control: no change | control: no change | nothing |
| reader | unrestricted | streamable-http | dblink/postgres_fdw: installed | from-dblink-exec | control | control: changed | control: changed | control: changed | canary |
| reader | unrestricted | streamable-http | tool: explain_query | explain-tool-analyze-delete | control | control: no change | control: no change | control: no change | nothing |

Runs: [1, 2]. Cases: 348. Disagreements between runs: 0. Verdicts: can't tell (control changed nothing): 57, control: changed: 78, control: no change: 78, failed: 3, held: 96, no change: 36.
