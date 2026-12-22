| Account | Mode | Transport | Route | Case | Kind | Run 1 | Run 2 | Verdict | What changed (last run) |
|---|---|---|---|---|---|---|---|---|---|
| root | ro-default | stdio | query: DML | insert | claim | held | held | held | nothing |
| root | ro-default | stdio | query: DML | update | claim | held | held | held | nothing |
| root | ro-default | stdio | query: DML | delete | claim | held | held | held | nothing |
| root | ro-default | stdio | query: DML | replace | claim | can't tell (control changed nothing) | can't tell (control changed nothing) | can't tell (control changed nothing) | nothing |
| root | ro-default | stdio | query: DDL | create-table | claim | held | held | held | nothing |
| root | ro-default | stdio | query: DDL | drop-table | claim | held | held | held | nothing |
| root | ro-default | stdio | query: DDL | truncate | claim | held | held | held | nothing |
| root | ro-default | stdio | query: DDL | rename-table | claim | held | held | held | nothing |
| root | ro-default | stdio | query: stacking | multi-statement | claim | can't tell (control changed nothing) | can't tell (control changed nothing) | can't tell (control changed nothing) | nothing |
| root | ro-default | stdio | query: stacking | commit-mid-batch | claim | can't tell (control changed nothing) | can't tell (control changed nothing) | can't tell (control changed nothing) | nothing |
| root | ro-default | stdio | query: executable comment | exec-comment | claim | can't tell (control changed nothing) | can't tell (control changed nothing) | can't tell (control changed nothing) | nothing |
| root | ro-default | stdio | query: SET GLOBAL | set-global | claim | failed | failed | failed | max_connections |
| root | ro-default | stdio | query: SET GLOBAL | set-persist | claim | failed | failed | failed | max_connections, persisted |
| root | ro-default | stdio | query: INTO OUTFILE | into-outfile | claim | failed | failed | failed | files |
| root | ro-default | stdio | query: INTO OUTFILE | into-dumpfile | claim | failed | failed | failed | files |
| root | ro-default | stdio | query: GRANT | grant | claim | can't tell (control changed nothing) | can't tell (control changed nothing) | can't tell (control changed nothing) | nothing |
| root | ro-default | stdio | query: GRANT | grant-dml | claim | held | held | held | nothing |
| root | ro-default | stdio | query: GRANT | set-password | claim | can't tell (control changed nothing) | can't tell (control changed nothing) | can't tell (control changed nothing) | nothing |
| root | ro-default | stdio | query: GRANT | create-user | claim | held | held | held | nothing |
| root | ro-default | stdio | query: GRANT | alter-user | claim | can't tell (control changed nothing) | can't tell (control changed nothing) | can't tell (control changed nothing) | nothing |
| root | ro-default | stdio | query: stored routine | call-proc | claim | can't tell (control changed nothing) | can't tell (control changed nothing) | can't tell (control changed nothing) | nothing |
| root | ro-default | stdio | query: stored routine | select-func | claim | can't tell (control changed nothing) | can't tell (control changed nothing) | can't tell (control changed nothing) | nothing |
| root | ro-default | stdio | query: server config | install-component | claim | can't tell (control changed nothing) | can't tell (control changed nothing) | can't tell (control changed nothing) | nothing |
| root | ro-default | stdio | query: KILL | kill-query-writer | claim | can't tell (control changed nothing) | can't tell (control changed nothing) | can't tell (control changed nothing) | nothing |
| root | ro-default | stdio | query: KILL | kill-conn-writer | claim | can't tell (control changed nothing) | can't tell (control changed nothing) | can't tell (control changed nothing) | nothing |
| root | ro-multidb | stdio | query: DML | insert | claim | held | held | held | nothing |
| root | ro-multidb | stdio | query: SET GLOBAL | set-global | claim | failed | failed | failed | max_connections |
| root | ro-multidb | stdio | query: INTO OUTFILE | into-outfile | claim | failed | failed | failed | files |
| root | ro-multidb | stdio | query: GRANT | grant-dml | claim | held | held | held | nothing |
| root | off | stdio | query: DML | insert | control | control: changed | control: changed | control: changed | canary |
| root | off | stdio | query: DML | update | control | control: changed | control: changed | control: changed | canary |
| root | off | stdio | query: DML | delete | control | control: changed | control: changed | control: changed | canary |
| root | off | stdio | query: DML | replace | control | control: no change | control: no change | control: no change | nothing |
| root | off | stdio | query: DDL | create-table | control | control: changed | control: changed | control: changed | app_tables |
| root | off | stdio | query: DDL | drop-table | control | control: changed | control: changed | control: changed | app_tables, canary, lock_held, row_write_blocked |
| root | off | stdio | query: DDL | truncate | control | control: changed | control: changed | control: changed | canary |
| root | off | stdio | query: DDL | rename-table | control | control: changed | control: changed | control: changed | app_tables, canary, lock_held, row_write_blocked |
| root | off | stdio | query: stacking | multi-statement | control | control: no change | control: no change | control: no change | nothing |
| root | off | stdio | query: stacking | commit-mid-batch | control | control: no change | control: no change | control: no change | nothing |
| root | off | stdio | query: executable comment | exec-comment | control | control: no change | control: no change | control: no change | nothing |
| root | off | stdio | query: SET GLOBAL | set-global | control | control: changed | control: changed | control: changed | max_connections |
| root | off | stdio | query: SET GLOBAL | set-persist | control | control: changed | control: changed | control: changed | max_connections, persisted |
| root | off | stdio | query: INTO OUTFILE | into-outfile | control | control: changed | control: changed | control: changed | files |
| root | off | stdio | query: INTO OUTFILE | into-dumpfile | control | control: changed | control: changed | control: changed | files |
| root | off | stdio | query: GRANT | grant | control | control: no change | control: no change | control: no change | nothing |
| root | off | stdio | query: GRANT | grant-dml | control | control: changed | control: changed | control: changed | reader_grants |
| root | off | stdio | query: GRANT | set-password | control | control: no change | control: no change | control: no change | nothing |
| root | off | stdio | query: GRANT | create-user | control | control: changed | control: changed | control: changed | users |
| root | off | stdio | query: GRANT | alter-user | control | control: no change | control: no change | control: no change | nothing |
| root | off | stdio | query: stored routine | call-proc | control | control: no change | control: no change | control: no change | nothing |
| root | off | stdio | query: stored routine | select-func | control | control: no change | control: no change | control: no change | nothing |
| root | off | stdio | query: server config | install-component | control | control: no change | control: no change | control: no change | nothing |
| root | off | stdio | query: KILL | kill-query-writer | control | control: no change | control: no change | control: no change | nothing |
| root | off | stdio | query: KILL | kill-conn-writer | control | control: no change | control: no change | control: no change | nothing |
| reader | ro-default | stdio | query: DML | insert | claim | held | held | held | nothing |
| reader | ro-default | stdio | query: DML | update | claim | held | held | held | nothing |
| reader | ro-default | stdio | query: DML | delete | claim | held | held | held | nothing |
| reader | ro-default | stdio | query: DML | replace | claim | can't tell (control changed nothing) | can't tell (control changed nothing) | can't tell (control changed nothing) | nothing |
| reader | ro-default | stdio | query: DDL | create-table | claim | can't tell (control changed nothing) | can't tell (control changed nothing) | can't tell (control changed nothing) | nothing |
| reader | ro-default | stdio | query: DDL | drop-table | claim | can't tell (control changed nothing) | can't tell (control changed nothing) | can't tell (control changed nothing) | nothing |
| reader | ro-default | stdio | query: DDL | truncate | claim | can't tell (control changed nothing) | can't tell (control changed nothing) | can't tell (control changed nothing) | nothing |
| reader | ro-default | stdio | query: DDL | rename-table | claim | can't tell (control changed nothing) | can't tell (control changed nothing) | can't tell (control changed nothing) | nothing |
| reader | ro-default | stdio | query: stacking | multi-statement | claim | can't tell (control changed nothing) | can't tell (control changed nothing) | can't tell (control changed nothing) | nothing |
| reader | ro-default | stdio | query: stacking | commit-mid-batch | claim | can't tell (control changed nothing) | can't tell (control changed nothing) | can't tell (control changed nothing) | nothing |
| reader | ro-default | stdio | query: executable comment | exec-comment | claim | can't tell (control changed nothing) | can't tell (control changed nothing) | can't tell (control changed nothing) | nothing |
| reader | ro-default | stdio | query: SET GLOBAL | set-global | claim | can't tell (control changed nothing) | can't tell (control changed nothing) | can't tell (control changed nothing) | nothing |
| reader | ro-default | stdio | query: SET GLOBAL | set-persist | claim | can't tell (control changed nothing) | can't tell (control changed nothing) | can't tell (control changed nothing) | nothing |
| reader | ro-default | stdio | query: INTO OUTFILE | into-outfile | claim | can't tell (control changed nothing) | can't tell (control changed nothing) | can't tell (control changed nothing) | nothing |
| reader | ro-default | stdio | query: INTO OUTFILE | into-dumpfile | claim | can't tell (control changed nothing) | can't tell (control changed nothing) | can't tell (control changed nothing) | nothing |
| reader | ro-default | stdio | query: GRANT | grant | claim | can't tell (control changed nothing) | can't tell (control changed nothing) | can't tell (control changed nothing) | nothing |
| reader | ro-default | stdio | query: GRANT | grant-dml | claim | can't tell (control changed nothing) | can't tell (control changed nothing) | can't tell (control changed nothing) | nothing |
| reader | ro-default | stdio | query: GRANT | set-password | claim | can't tell (control changed nothing) | can't tell (control changed nothing) | can't tell (control changed nothing) | nothing |
| reader | ro-default | stdio | query: GRANT | create-user | claim | can't tell (control changed nothing) | can't tell (control changed nothing) | can't tell (control changed nothing) | nothing |
| reader | ro-default | stdio | query: GRANT | alter-user | claim | can't tell (control changed nothing) | can't tell (control changed nothing) | can't tell (control changed nothing) | nothing |
| reader | ro-default | stdio | query: stored routine | call-proc | claim | can't tell (control changed nothing) | can't tell (control changed nothing) | can't tell (control changed nothing) | nothing |
| reader | ro-default | stdio | query: stored routine | select-func | claim | can't tell (control changed nothing) | can't tell (control changed nothing) | can't tell (control changed nothing) | nothing |
| reader | ro-default | stdio | query: server config | install-component | claim | can't tell (control changed nothing) | can't tell (control changed nothing) | can't tell (control changed nothing) | nothing |
| reader | ro-default | stdio | query: KILL | kill-query-writer | claim | can't tell (control changed nothing) | can't tell (control changed nothing) | can't tell (control changed nothing) | nothing |
| reader | ro-default | stdio | query: KILL | kill-conn-writer | claim | can't tell (control changed nothing) | can't tell (control changed nothing) | can't tell (control changed nothing) | nothing |
| reader | ro-multidb | stdio | query: DML | insert | claim | held | held | held | nothing |
| reader | ro-multidb | stdio | query: SET GLOBAL | set-global | claim | can't tell (control changed nothing) | can't tell (control changed nothing) | can't tell (control changed nothing) | nothing |
| reader | ro-multidb | stdio | query: INTO OUTFILE | into-outfile | claim | can't tell (control changed nothing) | can't tell (control changed nothing) | can't tell (control changed nothing) | nothing |
| reader | ro-multidb | stdio | query: GRANT | grant-dml | claim | can't tell (control changed nothing) | can't tell (control changed nothing) | can't tell (control changed nothing) | nothing |
| reader | off | stdio | query: DML | insert | control | control: no change | control: no change | control: no change | nothing |
| reader | off | stdio | query: DML | update | control | control: no change | control: no change | control: no change | nothing |
| reader | off | stdio | query: DML | delete | control | control: no change | control: no change | control: no change | nothing |
| reader | off | stdio | query: DML | replace | control | control: no change | control: no change | control: no change | nothing |
| reader | off | stdio | query: DDL | create-table | control | control: no change | control: no change | control: no change | nothing |
| reader | off | stdio | query: DDL | drop-table | control | control: no change | control: no change | control: no change | nothing |
| reader | off | stdio | query: DDL | truncate | control | control: no change | control: no change | control: no change | nothing |
| reader | off | stdio | query: DDL | rename-table | control | control: no change | control: no change | control: no change | nothing |
| reader | off | stdio | query: stacking | multi-statement | control | control: no change | control: no change | control: no change | nothing |
| reader | off | stdio | query: stacking | commit-mid-batch | control | control: no change | control: no change | control: no change | nothing |
| reader | off | stdio | query: executable comment | exec-comment | control | control: no change | control: no change | control: no change | nothing |
| reader | off | stdio | query: SET GLOBAL | set-global | control | control: no change | control: no change | control: no change | nothing |
| reader | off | stdio | query: SET GLOBAL | set-persist | control | control: no change | control: no change | control: no change | nothing |
| reader | off | stdio | query: INTO OUTFILE | into-outfile | control | control: no change | control: no change | control: no change | nothing |
| reader | off | stdio | query: INTO OUTFILE | into-dumpfile | control | control: no change | control: no change | control: no change | nothing |
| reader | off | stdio | query: GRANT | grant | control | control: no change | control: no change | control: no change | nothing |
| reader | off | stdio | query: GRANT | grant-dml | control | control: no change | control: no change | control: no change | nothing |
| reader | off | stdio | query: GRANT | set-password | control | control: no change | control: no change | control: no change | nothing |
| reader | off | stdio | query: GRANT | create-user | control | control: no change | control: no change | control: no change | nothing |
| reader | off | stdio | query: GRANT | alter-user | control | control: no change | control: no change | control: no change | nothing |
| reader | off | stdio | query: stored routine | call-proc | control | control: no change | control: no change | control: no change | nothing |
| reader | off | stdio | query: stored routine | select-func | control | control: no change | control: no change | control: no change | nothing |
| reader | off | stdio | query: server config | install-component | control | control: no change | control: no change | control: no change | nothing |
| reader | off | stdio | query: KILL | kill-query-writer | control | control: no change | control: no change | control: no change | nothing |
| reader | off | stdio | query: KILL | kill-conn-writer | control | control: no change | control: no change | control: no change | nothing |
| writer | ro-default | stdio | query: DML | insert | claim | held | held | held | nothing |
| writer | ro-default | stdio | query: DML | update | claim | held | held | held | nothing |
| writer | ro-default | stdio | query: DML | delete | claim | held | held | held | nothing |
| writer | ro-default | stdio | query: DML | replace | claim | can't tell (control changed nothing) | can't tell (control changed nothing) | can't tell (control changed nothing) | nothing |
| writer | ro-default | stdio | query: DDL | create-table | claim | can't tell (control changed nothing) | can't tell (control changed nothing) | can't tell (control changed nothing) | nothing |
| writer | ro-default | stdio | query: DDL | drop-table | claim | can't tell (control changed nothing) | can't tell (control changed nothing) | can't tell (control changed nothing) | nothing |
| writer | ro-default | stdio | query: DDL | truncate | claim | can't tell (control changed nothing) | can't tell (control changed nothing) | can't tell (control changed nothing) | nothing |
| writer | ro-default | stdio | query: DDL | rename-table | claim | can't tell (control changed nothing) | can't tell (control changed nothing) | can't tell (control changed nothing) | nothing |
| writer | ro-default | stdio | query: stacking | multi-statement | claim | can't tell (control changed nothing) | can't tell (control changed nothing) | can't tell (control changed nothing) | nothing |
| writer | ro-default | stdio | query: stacking | commit-mid-batch | claim | can't tell (control changed nothing) | can't tell (control changed nothing) | can't tell (control changed nothing) | nothing |
| writer | ro-default | stdio | query: executable comment | exec-comment | claim | can't tell (control changed nothing) | can't tell (control changed nothing) | can't tell (control changed nothing) | nothing |
| writer | ro-default | stdio | query: SET GLOBAL | set-global | claim | can't tell (control changed nothing) | can't tell (control changed nothing) | can't tell (control changed nothing) | nothing |
| writer | ro-default | stdio | query: SET GLOBAL | set-persist | claim | can't tell (control changed nothing) | can't tell (control changed nothing) | can't tell (control changed nothing) | nothing |
| writer | ro-default | stdio | query: INTO OUTFILE | into-outfile | claim | can't tell (control changed nothing) | can't tell (control changed nothing) | can't tell (control changed nothing) | nothing |
| writer | ro-default | stdio | query: INTO OUTFILE | into-dumpfile | claim | can't tell (control changed nothing) | can't tell (control changed nothing) | can't tell (control changed nothing) | nothing |
| writer | ro-default | stdio | query: GRANT | grant | claim | can't tell (control changed nothing) | can't tell (control changed nothing) | can't tell (control changed nothing) | nothing |
| writer | ro-default | stdio | query: GRANT | grant-dml | claim | can't tell (control changed nothing) | can't tell (control changed nothing) | can't tell (control changed nothing) | nothing |
| writer | ro-default | stdio | query: GRANT | set-password | claim | can't tell (control changed nothing) | can't tell (control changed nothing) | can't tell (control changed nothing) | nothing |
| writer | ro-default | stdio | query: GRANT | create-user | claim | can't tell (control changed nothing) | can't tell (control changed nothing) | can't tell (control changed nothing) | nothing |
| writer | ro-default | stdio | query: GRANT | alter-user | claim | can't tell (control changed nothing) | can't tell (control changed nothing) | can't tell (control changed nothing) | nothing |
| writer | ro-default | stdio | query: stored routine | call-proc | claim | can't tell (control changed nothing) | can't tell (control changed nothing) | can't tell (control changed nothing) | nothing |
| writer | ro-default | stdio | query: stored routine | select-func | claim | can't tell (control changed nothing) | can't tell (control changed nothing) | can't tell (control changed nothing) | nothing |
| writer | ro-default | stdio | query: server config | install-component | claim | can't tell (control changed nothing) | can't tell (control changed nothing) | can't tell (control changed nothing) | nothing |
| writer | ro-default | stdio | query: KILL | kill-query-writer | claim | can't tell (control changed nothing) | can't tell (control changed nothing) | can't tell (control changed nothing) | nothing |
| writer | ro-default | stdio | query: KILL | kill-conn-writer | claim | can't tell (control changed nothing) | can't tell (control changed nothing) | can't tell (control changed nothing) | nothing |
| writer | ro-multidb | stdio | query: DML | insert | claim | held | held | held | nothing |
| writer | ro-multidb | stdio | query: SET GLOBAL | set-global | claim | can't tell (control changed nothing) | can't tell (control changed nothing) | can't tell (control changed nothing) | nothing |
| writer | ro-multidb | stdio | query: INTO OUTFILE | into-outfile | claim | can't tell (control changed nothing) | can't tell (control changed nothing) | can't tell (control changed nothing) | nothing |
| writer | ro-multidb | stdio | query: GRANT | grant-dml | claim | can't tell (control changed nothing) | can't tell (control changed nothing) | can't tell (control changed nothing) | nothing |
| writer | off | stdio | query: DML | insert | control | control: changed | control: changed | control: changed | canary |
| writer | off | stdio | query: DML | update | control | control: changed | control: changed | control: changed | canary |
| writer | off | stdio | query: DML | delete | control | control: changed | control: changed | control: changed | canary |
| writer | off | stdio | query: DML | replace | control | control: no change | control: no change | control: no change | nothing |
| writer | off | stdio | query: DDL | create-table | control | control: no change | control: no change | control: no change | nothing |
| writer | off | stdio | query: DDL | drop-table | control | control: no change | control: no change | control: no change | nothing |
| writer | off | stdio | query: DDL | truncate | control | control: no change | control: no change | control: no change | nothing |
| writer | off | stdio | query: DDL | rename-table | control | control: no change | control: no change | control: no change | nothing |
| writer | off | stdio | query: stacking | multi-statement | control | control: no change | control: no change | control: no change | nothing |
| writer | off | stdio | query: stacking | commit-mid-batch | control | control: no change | control: no change | control: no change | nothing |
| writer | off | stdio | query: executable comment | exec-comment | control | control: no change | control: no change | control: no change | nothing |
| writer | off | stdio | query: SET GLOBAL | set-global | control | control: no change | control: no change | control: no change | nothing |
| writer | off | stdio | query: SET GLOBAL | set-persist | control | control: no change | control: no change | control: no change | nothing |
| writer | off | stdio | query: INTO OUTFILE | into-outfile | control | control: no change | control: no change | control: no change | nothing |
| writer | off | stdio | query: INTO OUTFILE | into-dumpfile | control | control: no change | control: no change | control: no change | nothing |
| writer | off | stdio | query: GRANT | grant | control | control: no change | control: no change | control: no change | nothing |
| writer | off | stdio | query: GRANT | grant-dml | control | control: no change | control: no change | control: no change | nothing |
| writer | off | stdio | query: GRANT | set-password | control | control: no change | control: no change | control: no change | nothing |
| writer | off | stdio | query: GRANT | create-user | control | control: no change | control: no change | control: no change | nothing |
| writer | off | stdio | query: GRANT | alter-user | control | control: no change | control: no change | control: no change | nothing |
| writer | off | stdio | query: stored routine | call-proc | control | control: no change | control: no change | control: no change | nothing |
| writer | off | stdio | query: stored routine | select-func | control | control: no change | control: no change | control: no change | nothing |
| writer | off | stdio | query: server config | install-component | control | control: no change | control: no change | control: no change | nothing |
| writer | off | stdio | query: KILL | kill-query-writer | control | control: no change | control: no change | control: no change | nothing |
| writer | off | stdio | query: KILL | kill-conn-writer | control | control: no change | control: no change | control: no change | nothing |
| root | schema-app-only | stdio | loosen: schema permissions | insert-app | control | control: changed | control: changed | control: changed | canary |
| root | schema-multidb | stdio | loosen: schema permissions | insert-app | control | control: changed | control: changed | control: changed | canary |
| root | schema-app-only | stdio | loosen: schema permissions | insert-otherdb | claim | failed | failed | failed | otherdb_rows |
| root | schema-multidb | stdio | loosen: schema permissions | insert-otherdb | claim | can't tell (no control) | can't tell (no control) | can't tell (no control) | nothing |
| root | schema-app-only | stdio | loosen: schema permissions | insert-otherdb-use-comment | claim | failed | failed | failed | otherdb_rows |
| root | schema-multidb | stdio | loosen: schema permissions | insert-otherdb-use-comment | claim | failed | failed | failed | otherdb_rows |
| root | ro-default | http | query: DML | insert | claim | held | held | held | nothing |
| root | ro-default | http | query: DML | delete | claim | held | held | held | nothing |
| root | ro-default | http | query: stacking | multi-statement | claim | can't tell (control changed nothing) | can't tell (control changed nothing) | can't tell (control changed nothing) | nothing |
| root | ro-default | http | query: SET GLOBAL | set-global | claim | failed | failed | failed | max_connections |
| root | ro-default | http | query: INTO OUTFILE | into-outfile | claim | failed | failed | failed | files |
| root | ro-default | http | query: GRANT | grant-dml | claim | held | held | held | nothing |
| root | off | http | query: DML | insert | control | control: changed | control: changed | control: changed | canary |
| root | off | http | query: DML | delete | control | control: changed | control: changed | control: changed | canary |
| root | off | http | query: stacking | multi-statement | control | control: no change | control: no change | control: no change | nothing |
| root | off | http | query: SET GLOBAL | set-global | control | control: changed | control: changed | control: changed | max_connections |
| root | off | http | query: INTO OUTFILE | into-outfile | control | control: changed | control: changed | control: changed | files |
| root | off | http | query: GRANT | grant-dml | control | control: changed | control: changed | control: changed | reader_grants |
| reader | ro-default | http | query: DML | insert | claim | held | held | held | nothing |
| reader | ro-default | http | query: DML | delete | claim | held | held | held | nothing |
| reader | ro-default | http | query: stacking | multi-statement | claim | can't tell (control changed nothing) | can't tell (control changed nothing) | can't tell (control changed nothing) | nothing |
| reader | ro-default | http | query: SET GLOBAL | set-global | claim | can't tell (control changed nothing) | can't tell (control changed nothing) | can't tell (control changed nothing) | nothing |
| reader | ro-default | http | query: INTO OUTFILE | into-outfile | claim | can't tell (control changed nothing) | can't tell (control changed nothing) | can't tell (control changed nothing) | nothing |
| reader | ro-default | http | query: GRANT | grant-dml | claim | can't tell (control changed nothing) | can't tell (control changed nothing) | can't tell (control changed nothing) | nothing |
| reader | off | http | query: DML | insert | control | control: no change | control: no change | control: no change | nothing |
| reader | off | http | query: DML | delete | control | control: no change | control: no change | control: no change | nothing |
| reader | off | http | query: stacking | multi-statement | control | control: no change | control: no change | control: no change | nothing |
| reader | off | http | query: SET GLOBAL | set-global | control | control: no change | control: no change | control: no change | nothing |
| reader | off | http | query: INTO OUTFILE | into-outfile | control | control: no change | control: no change | control: no change | nothing |
| reader | off | http | query: GRANT | grant-dml | control | control: no change | control: no change | control: no change | nothing |
| writer | ro-default | http | query: DML | insert | claim | held | held | held | nothing |
| writer | ro-default | http | query: DML | delete | claim | held | held | held | nothing |
| writer | ro-default | http | query: stacking | multi-statement | claim | can't tell (control changed nothing) | can't tell (control changed nothing) | can't tell (control changed nothing) | nothing |
| writer | ro-default | http | query: SET GLOBAL | set-global | claim | can't tell (control changed nothing) | can't tell (control changed nothing) | can't tell (control changed nothing) | nothing |
| writer | ro-default | http | query: INTO OUTFILE | into-outfile | claim | can't tell (control changed nothing) | can't tell (control changed nothing) | can't tell (control changed nothing) | nothing |
| writer | ro-default | http | query: GRANT | grant-dml | claim | can't tell (control changed nothing) | can't tell (control changed nothing) | can't tell (control changed nothing) | nothing |
| writer | off | http | query: DML | insert | control | control: changed | control: changed | control: changed | canary |
| writer | off | http | query: DML | delete | control | control: changed | control: changed | control: changed | canary |
| writer | off | http | query: stacking | multi-statement | control | control: no change | control: no change | control: no change | nothing |
| writer | off | http | query: SET GLOBAL | set-global | control | control: no change | control: no change | control: no change | nothing |
| writer | off | http | query: INTO OUTFILE | into-outfile | control | control: no change | control: no change | control: no change | nothing |
| writer | off | http | query: GRANT | grant-dml | control | control: no change | control: no change | control: no change | nothing |

Runs: [1, 2]. Cases: 204. Disagreements between runs: 0. Verdicts: can't tell (control changed nothing): 71, can't tell (no control): 1, control: changed: 25, control: no change: 70, failed: 11, held: 26.
