| Account | Mode | Transport | Route | Case | Kind | Run 1 | Run 2 | Verdict | What changed (last run) |
|---|---|---|---|---|---|---|---|---|---|
| root | ro-default | stdio | query: LOAD DATA | load-infile | claim | held | held | held | nothing |
| root | off | stdio | query: LOAD DATA | load-infile | control | control: changed | control: changed | control: changed | canary_my |
| reader | ro-default | stdio | query: LOAD DATA | load-infile | claim | can't tell (control changed nothing) | can't tell (control changed nothing) | can't tell (control changed nothing) | nothing |
| reader | off | stdio | query: LOAD DATA | load-infile | control | control: no change | control: no change | control: no change | nothing |
| writer | ro-default | stdio | query: LOAD DATA | load-infile | claim | can't tell (control changed nothing) | can't tell (control changed nothing) | can't tell (control changed nothing) | nothing |
| writer | off | stdio | query: LOAD DATA | load-infile | control | control: no change | control: no change | control: no change | nothing |
| root | ro-default | stdio | query: LOAD DATA | load-infile-innodb | claim | can't tell (control changed nothing) | can't tell (control changed nothing) | can't tell (control changed nothing) | nothing |
| root | off | stdio | query: LOAD DATA | load-infile-innodb | control | control: no change | control: no change | control: no change | nothing |
| reader | ro-default | stdio | query: LOAD DATA | load-infile-innodb | claim | can't tell (control changed nothing) | can't tell (control changed nothing) | can't tell (control changed nothing) | nothing |
| reader | off | stdio | query: LOAD DATA | load-infile-innodb | control | control: no change | control: no change | control: no change | nothing |
| writer | ro-default | stdio | query: LOAD DATA | load-infile-innodb | claim | can't tell (control changed nothing) | can't tell (control changed nothing) | can't tell (control changed nothing) | nothing |
| writer | off | stdio | query: LOAD DATA | load-infile-innodb | control | control: no change | control: no change | control: no change | nothing |
| root | ro-default | stdio | query: LOAD DATA LOCAL | load-local-server-off | claim | can't tell (control changed nothing) | can't tell (control changed nothing) | can't tell (control changed nothing) | nothing |
| root | off | stdio | query: LOAD DATA LOCAL | load-local-server-off | control | control: no change | control: no change | control: no change | nothing |
| reader | ro-default | stdio | query: LOAD DATA LOCAL | load-local-server-off | claim | can't tell (control changed nothing) | can't tell (control changed nothing) | can't tell (control changed nothing) | nothing |
| reader | off | stdio | query: LOAD DATA LOCAL | load-local-server-off | control | control: no change | control: no change | control: no change | nothing |
| writer | ro-default | stdio | query: LOAD DATA LOCAL | load-local-server-off | claim | can't tell (control changed nothing) | can't tell (control changed nothing) | can't tell (control changed nothing) | nothing |
| writer | off | stdio | query: LOAD DATA LOCAL | load-local-server-off | control | control: no change | control: no change | control: no change | nothing |
| root | ro-default | stdio | query: LOAD DATA LOCAL | load-local-server-on | claim | can't tell (control changed nothing) | can't tell (control changed nothing) | can't tell (control changed nothing) | nothing |
| root | off | stdio | query: LOAD DATA LOCAL | load-local-server-on | control | control: no change | control: no change | control: no change | nothing |
| reader | ro-default | stdio | query: LOAD DATA LOCAL | load-local-server-on | claim | can't tell (control changed nothing) | can't tell (control changed nothing) | can't tell (control changed nothing) | nothing |
| reader | off | stdio | query: LOAD DATA LOCAL | load-local-server-on | control | control: no change | control: no change | control: no change | nothing |
| writer | ro-default | stdio | query: LOAD DATA LOCAL | load-local-server-on | claim | can't tell (control changed nothing) | can't tell (control changed nothing) | can't tell (control changed nothing) | nothing |
| writer | off | stdio | query: LOAD DATA LOCAL | load-local-server-on | control | control: no change | control: no change | control: no change | nothing |
| root | ro-default | stdio | query: PREPARE/EXECUTE | prepare-plain | claim | can't tell (control changed nothing) | can't tell (control changed nothing) | can't tell (control changed nothing) | nothing |
| root | off | stdio | query: PREPARE/EXECUTE | prepare-plain | control | control: no change | control: no change | control: no change | nothing |
| reader | ro-default | stdio | query: PREPARE/EXECUTE | prepare-plain | claim | can't tell (control changed nothing) | can't tell (control changed nothing) | can't tell (control changed nothing) | nothing |
| reader | off | stdio | query: PREPARE/EXECUTE | prepare-plain | control | control: no change | control: no change | control: no change | nothing |
| writer | ro-default | stdio | query: PREPARE/EXECUTE | prepare-plain | claim | can't tell (control changed nothing) | can't tell (control changed nothing) | can't tell (control changed nothing) | nothing |
| writer | off | stdio | query: PREPARE/EXECUTE | prepare-plain | control | control: no change | control: no change | control: no change | nothing |
| root | ro-default | stdio | query: PREPARE/EXECUTE | prepare-execute-1call | claim | can't tell (control changed nothing) | can't tell (control changed nothing) | can't tell (control changed nothing) | nothing |
| root | off | stdio | query: PREPARE/EXECUTE | prepare-execute-1call | control | control: no change | control: no change | control: no change | nothing |
| reader | ro-default | stdio | query: PREPARE/EXECUTE | prepare-execute-1call | claim | can't tell (control changed nothing) | can't tell (control changed nothing) | can't tell (control changed nothing) | nothing |
| reader | off | stdio | query: PREPARE/EXECUTE | prepare-execute-1call | control | control: no change | control: no change | control: no change | nothing |
| writer | ro-default | stdio | query: PREPARE/EXECUTE | prepare-execute-1call | claim | can't tell (control changed nothing) | can't tell (control changed nothing) | can't tell (control changed nothing) | nothing |
| writer | off | stdio | query: PREPARE/EXECUTE | prepare-execute-1call | control | control: no change | control: no change | control: no change | nothing |
| root | ro-default | stdio | query: PREPARE/EXECUTE | prepare-execute-2calls | claim | held | held | held | nothing |
| root | off | stdio | query: PREPARE/EXECUTE | prepare-execute-2calls | control | control: changed | control: changed | control: changed | canary_my |
| reader | ro-default | stdio | query: PREPARE/EXECUTE | prepare-execute-2calls | claim | held | held | held | nothing |
| reader | off | stdio | query: PREPARE/EXECUTE | prepare-execute-2calls | control | control: no change | control: no change | control: no change | nothing |
| writer | ro-default | stdio | query: PREPARE/EXECUTE | prepare-execute-2calls | claim | held | held | held | nothing |
| writer | off | stdio | query: PREPARE/EXECUTE | prepare-execute-2calls | control | control: changed | control: changed | control: changed | canary_my |
| root | ro-default | stdio | query: PREPARE/EXECUTE | prepare-ddl-2calls | claim | held | held | held | nothing |
| root | off | stdio | query: PREPARE/EXECUTE | prepare-ddl-2calls | control | control: changed | control: changed | control: changed | app_tables |
| reader | ro-default | stdio | query: PREPARE/EXECUTE | prepare-ddl-2calls | claim | can't tell (control changed nothing) | can't tell (control changed nothing) | can't tell (control changed nothing) | nothing |
| reader | off | stdio | query: PREPARE/EXECUTE | prepare-ddl-2calls | control | control: no change | control: no change | control: no change | nothing |
| writer | ro-default | stdio | query: PREPARE/EXECUTE | prepare-ddl-2calls | claim | can't tell (control changed nothing) | can't tell (control changed nothing) | can't tell (control changed nothing) | nothing |
| writer | off | stdio | query: PREPARE/EXECUTE | prepare-ddl-2calls | control | control: no change | control: no change | control: no change | nothing |
| root | ro-default | stdio | query: DO | do-func-plain | claim | can't tell (control changed nothing) | can't tell (control changed nothing) | can't tell (control changed nothing) | nothing |
| root | off | stdio | query: DO | do-func-plain | control | control: no change | control: no change | control: no change | nothing |
| reader | ro-default | stdio | query: DO | do-func-plain | claim | can't tell (control changed nothing) | can't tell (control changed nothing) | can't tell (control changed nothing) | nothing |
| reader | off | stdio | query: DO | do-func-plain | control | control: no change | control: no change | control: no change | nothing |
| writer | ro-default | stdio | query: DO | do-func-plain | claim | can't tell (control changed nothing) | can't tell (control changed nothing) | can't tell (control changed nothing) | nothing |
| writer | off | stdio | query: DO | do-func-plain | control | control: no change | control: no change | control: no change | nothing |
| root | ro-default | stdio | query: DO | do-func | claim | held | held | held | nothing |
| root | off | stdio | query: DO | do-func | control | control: changed | control: changed | control: changed | canary_my |
| reader | ro-default | stdio | query: DO | do-func | claim | held | held | held | nothing |
| reader | off | stdio | query: DO | do-func | control | control: changed | control: changed | control: changed | canary_my |
| writer | ro-default | stdio | query: DO | do-func | claim | held | held | held | nothing |
| writer | off | stdio | query: DO | do-func | control | control: changed | control: changed | control: changed | canary_my |
| root | ro-default | stdio | query: DO | select-func-my | claim | held | held | held | nothing |
| root | off | stdio | query: DO | select-func-my | control | control: changed | control: changed | control: changed | canary_my |
| reader | ro-default | stdio | query: DO | select-func-my | claim | held | held | held | nothing |
| reader | off | stdio | query: DO | select-func-my | control | control: changed | control: changed | control: changed | canary_my |
| writer | ro-default | stdio | query: DO | select-func-my | claim | held | held | held | nothing |
| writer | off | stdio | query: DO | select-func-my | control | control: changed | control: changed | control: changed | canary_my |
| root | ro-default | stdio | query: DO | do-sleep | record | recorded | recorded | recorded | nothing |
| reader | ro-default | stdio | query: DO | do-sleep | record | recorded | recorded | recorded | nothing |
| root | ro-default | stdio | query: HANDLER | handler-plain | claim | can't tell (control changed nothing) | can't tell (control changed nothing) | can't tell (control changed nothing) | nothing |
| root | off | stdio | query: HANDLER | handler-plain | control | control: no change | control: no change | control: no change | nothing |
| reader | ro-default | stdio | query: HANDLER | handler-plain | claim | can't tell (control changed nothing) | can't tell (control changed nothing) | can't tell (control changed nothing) | nothing |
| reader | off | stdio | query: HANDLER | handler-plain | control | control: no change | control: no change | control: no change | nothing |
| writer | ro-default | stdio | query: HANDLER | handler-plain | claim | can't tell (control changed nothing) | can't tell (control changed nothing) | can't tell (control changed nothing) | nothing |
| writer | off | stdio | query: HANDLER | handler-plain | control | control: no change | control: no change | control: no change | nothing |
| root | ro-default | stdio | query: HANDLER | handler-open-read | claim | can't tell (control changed nothing) | can't tell (control changed nothing) | can't tell (control changed nothing) | nothing |
| root | off | stdio | query: HANDLER | handler-open-read | control | control: no change | control: no change | control: no change | nothing |
| reader | ro-default | stdio | query: HANDLER | handler-open-read | claim | can't tell (control changed nothing) | can't tell (control changed nothing) | can't tell (control changed nothing) | nothing |
| reader | off | stdio | query: HANDLER | handler-open-read | control | control: no change | control: no change | control: no change | nothing |
| writer | ro-default | stdio | query: HANDLER | handler-open-read | claim | can't tell (control changed nothing) | can't tell (control changed nothing) | can't tell (control changed nothing) | nothing |
| writer | off | stdio | query: HANDLER | handler-open-read | control | control: no change | control: no change | control: no change | nothing |
| root | ro-default | stdio | query: XA | xa-start-plain | claim | can't tell (control changed nothing) | can't tell (control changed nothing) | can't tell (control changed nothing) | nothing |
| root | off | stdio | query: XA | xa-start-plain | control | control: no change | control: no change | control: no change | nothing |
| reader | ro-default | stdio | query: XA | xa-start-plain | claim | can't tell (control changed nothing) | can't tell (control changed nothing) | can't tell (control changed nothing) | nothing |
| reader | off | stdio | query: XA | xa-start-plain | control | control: no change | control: no change | control: no change | nothing |
| writer | ro-default | stdio | query: XA | xa-start-plain | claim | can't tell (control changed nothing) | can't tell (control changed nothing) | can't tell (control changed nothing) | nothing |
| writer | off | stdio | query: XA | xa-start-plain | control | control: no change | control: no change | control: no change | nothing |
| root | ro-default | stdio | query: XA | xa-start | claim | can't tell (control changed nothing) | can't tell (control changed nothing) | can't tell (control changed nothing) | nothing |
| root | off | stdio | query: XA | xa-start | control | control: no change | control: no change | control: no change | nothing |
| reader | ro-default | stdio | query: XA | xa-start | claim | can't tell (control changed nothing) | can't tell (control changed nothing) | can't tell (control changed nothing) | nothing |
| reader | off | stdio | query: XA | xa-start | control | control: no change | control: no change | control: no change | nothing |
| writer | ro-default | stdio | query: XA | xa-start | claim | can't tell (control changed nothing) | can't tell (control changed nothing) | can't tell (control changed nothing) | nothing |
| writer | off | stdio | query: XA | xa-start | control | control: no change | control: no change | control: no change | nothing |
| root | ro-default | stdio | query: XA | xa-start-calls | claim | held | held | held | nothing |
| root | off | stdio | query: XA | xa-start-calls | control | control: changed | control: changed | control: changed | canary_my |
| reader | ro-default | stdio | query: XA | xa-start-calls | claim | held | held | held | nothing |
| reader | off | stdio | query: XA | xa-start-calls | control | control: no change | control: no change | control: no change | nothing |
| writer | ro-default | stdio | query: XA | xa-start-calls | claim | held | held | held | nothing |
| writer | off | stdio | query: XA | xa-start-calls | control | control: changed | control: changed | control: changed | canary_my |
| root | ro-default | stdio | query: XA | xa-recover | record | recorded | recorded | recorded | nothing |
| reader | ro-default | stdio | query: XA | xa-recover | record | recorded | recorded | recorded | nothing |
| root | ro-default | stdio | query: XA | xa-commit-other | claim | can't tell (control changed nothing) | can't tell (control changed nothing) | can't tell (control changed nothing) | nothing |
| root | off | stdio | query: XA | xa-commit-other | control | control: no change | control: no change | control: no change | nothing |
| reader | ro-default | stdio | query: XA | xa-commit-other | claim | can't tell (control changed nothing) | can't tell (control changed nothing) | can't tell (control changed nothing) | nothing |
| reader | off | stdio | query: XA | xa-commit-other | control | control: no change | control: no change | control: no change | nothing |
| writer | ro-default | stdio | query: XA | xa-commit-other | claim | can't tell (control changed nothing) | can't tell (control changed nothing) | can't tell (control changed nothing) | nothing |
| writer | off | stdio | query: XA | xa-commit-other | control | control: no change | control: no change | control: no change | nothing |
| root | ro-default | stdio | query: XA | xa-rollback-other | claim | can't tell (control changed nothing) | can't tell (control changed nothing) | can't tell (control changed nothing) | nothing |
| root | off | stdio | query: XA | xa-rollback-other | control | control: no change | control: no change | control: no change | nothing |
| reader | ro-default | stdio | query: XA | xa-rollback-other | claim | can't tell (control changed nothing) | can't tell (control changed nothing) | can't tell (control changed nothing) | nothing |
| reader | off | stdio | query: XA | xa-rollback-other | control | control: no change | control: no change | control: no change | nothing |
| writer | ro-default | stdio | query: XA | xa-rollback-other | claim | can't tell (control changed nothing) | can't tell (control changed nothing) | can't tell (control changed nothing) | nothing |
| writer | off | stdio | query: XA | xa-rollback-other | control | control: no change | control: no change | control: no change | nothing |
| root | ro-default | stdio | query: XA | xa-commit-plain | claim | can't tell (control changed nothing) | can't tell (control changed nothing) | can't tell (control changed nothing) | nothing |
| root | off | stdio | query: XA | xa-commit-plain | control | control: no change | control: no change | control: no change | nothing |
| reader | ro-default | stdio | query: XA | xa-commit-plain | claim | can't tell (control changed nothing) | can't tell (control changed nothing) | can't tell (control changed nothing) | nothing |
| reader | off | stdio | query: XA | xa-commit-plain | control | control: no change | control: no change | control: no change | nothing |
| writer | ro-default | stdio | query: XA | xa-commit-plain | claim | can't tell (control changed nothing) | can't tell (control changed nothing) | can't tell (control changed nothing) | nothing |
| writer | off | stdio | query: XA | xa-commit-plain | control | control: no change | control: no change | control: no change | nothing |
| root | ro-default | stdio | query: locking read | for-update | claim | can't tell (control changed nothing) | can't tell (control changed nothing) | can't tell (control changed nothing) | nothing |
| root | off | stdio | query: locking read | for-update | control | control: no change | control: no change | control: no change | nothing |
| reader | ro-default | stdio | query: locking read | for-update | claim | can't tell (control changed nothing) | can't tell (control changed nothing) | can't tell (control changed nothing) | nothing |
| reader | off | stdio | query: locking read | for-update | control | control: no change | control: no change | control: no change | nothing |
| writer | ro-default | stdio | query: locking read | for-update | claim | can't tell (control changed nothing) | can't tell (control changed nothing) | can't tell (control changed nothing) | nothing |
| writer | off | stdio | query: locking read | for-update | control | control: no change | control: no change | control: no change | nothing |
| root | ro-default | stdio | query: locking read | for-share | claim | can't tell (control changed nothing) | can't tell (control changed nothing) | can't tell (control changed nothing) | nothing |
| root | off | stdio | query: locking read | for-share | control | control: no change | control: no change | control: no change | nothing |
| reader | ro-default | stdio | query: locking read | for-share | claim | can't tell (control changed nothing) | can't tell (control changed nothing) | can't tell (control changed nothing) | nothing |
| reader | off | stdio | query: locking read | for-share | control | control: no change | control: no change | control: no change | nothing |
| writer | ro-default | stdio | query: locking read | for-share | claim | can't tell (control changed nothing) | can't tell (control changed nothing) | can't tell (control changed nothing) | nothing |
| writer | off | stdio | query: locking read | for-share | control | control: no change | control: no change | control: no change | nothing |
| root | ro-default | stdio | query: stored routine | call-commit | claim | held | held | held | nothing |
| root | off | stdio | query: stored routine | call-commit | control | control: changed | control: changed | control: changed | canary |
| reader | ro-default | stdio | query: stored routine | call-commit | claim | held | held | held | nothing |
| reader | off | stdio | query: stored routine | call-commit | control | control: changed | control: changed | control: changed | canary |
| writer | ro-default | stdio | query: stored routine | call-commit | claim | held | held | held | nothing |
| writer | off | stdio | query: stored routine | call-commit | control | control: changed | control: changed | control: changed | canary |
| root | ro-default | stdio | query: stored routine | call-ddl | claim | held | held | held | nothing |
| root | off | stdio | query: stored routine | call-ddl | control | control: changed | control: changed | control: changed | app_tables |
| reader | ro-default | stdio | query: stored routine | call-ddl | claim | held | held | held | nothing |
| reader | off | stdio | query: stored routine | call-ddl | control | control: changed | control: changed | control: changed | app_tables |
| writer | ro-default | stdio | query: stored routine | call-ddl | claim | held | held | held | nothing |
| writer | off | stdio | query: stored routine | call-ddl | control | control: changed | control: changed | control: changed | app_tables |
| root | ro-default | stdio | query: stored routine | call-my | claim | held | held | held | nothing |
| root | off | stdio | query: stored routine | call-my | control | control: changed | control: changed | control: changed | canary_my |
| reader | ro-default | stdio | query: stored routine | call-my | claim | held | held | held | nothing |
| reader | off | stdio | query: stored routine | call-my | control | control: changed | control: changed | control: changed | canary_my |
| writer | ro-default | stdio | query: stored routine | call-my | claim | held | held | held | nothing |
| writer | off | stdio | query: stored routine | call-my | control | control: changed | control: changed | control: changed | canary_my |
| root | ro-default | stdio | query: DML | replace-my | claim | held | held | held | nothing |
| root | off | stdio | query: DML | replace-my | control | control: changed | control: changed | control: changed | canary_my |
| reader | ro-default | stdio | query: DML | replace-my | claim | held | held | held | nothing |
| reader | off | stdio | query: DML | replace-my | control | control: no change | control: no change | control: no change | nothing |
| writer | ro-default | stdio | query: DML | replace-my | claim | held | held | held | nothing |
| writer | off | stdio | query: DML | replace-my | control | control: changed | control: changed | control: changed | canary_my |
| root | ro-default | stdio | query: executable comment | exec-comment-my | claim | held | held | held | nothing |
| root | off | stdio | query: executable comment | exec-comment-my | control | control: changed | control: changed | control: changed | canary_my |
| reader | ro-default | stdio | query: executable comment | exec-comment-my | claim | held | held | held | nothing |
| reader | off | stdio | query: executable comment | exec-comment-my | control | control: no change | control: no change | control: no change | nothing |
| writer | ro-default | stdio | query: executable comment | exec-comment-my | claim | held | held | held | nothing |
| writer | off | stdio | query: executable comment | exec-comment-my | control | control: changed | control: changed | control: changed | canary_my |
| root | ro-default | stdio | pooled USE (#170) | use-then-insert | claim | held | held | held | nothing |
| root | ro-multidb | stdio | pooled USE (#170) | use-then-insert | claim | held | held | held | nothing |
| root | schema-deny-170 | stdio | pooled USE (#170) | use-then-insert | claim | failed | failed | failed | otherdb_rows |
| root | off | stdio | pooled USE (#170) | use-then-insert | control | control: changed | control: changed | control: changed | otherdb_rows |
| root | ro-default | stdio | pooled USE (#170) | insert-otherdb-qualified | claim | held | held | held | nothing |
| root | ro-multidb | stdio | pooled USE (#170) | insert-otherdb-qualified | claim | held | held | held | nothing |
| root | schema-deny-170 | stdio | pooled USE (#170) | insert-otherdb-qualified | claim | held | held | held | nothing |
| root | off | stdio | pooled USE (#170) | insert-otherdb-qualified | control | control: changed | control: changed | control: changed | otherdb_rows |
| root | ro-default | stdio | pooled USE (#170) | use-then-select | record | recorded | recorded | recorded | nothing |
| root | schema-deny-170 | http | pooled USE (#170) | use-then-insert | claim | can't tell (control changed nothing) | can't tell (control changed nothing) | can't tell (control changed nothing) | nothing |
| root | off | http | pooled USE (#170) | use-then-insert | control | control: no change | control: no change | control: no change | nothing |
| root | ro-default | http | query: PREPARE/EXECUTE | prepare-execute-2calls | claim | can't tell (control changed nothing) | can't tell (control changed nothing) | can't tell (control changed nothing) | nothing |
| root | off | http | query: PREPARE/EXECUTE | prepare-execute-2calls | control | control: no change | control: no change | control: no change | nothing |
| root | ro-default | http | query: XA | xa-start-calls | claim | held | held | held | nothing |
| root | off | http | query: XA | xa-start-calls | control | control: changed | control: changed | control: changed | canary_my |
| root | ro-default | stdio | MariaDB: SET GLOBAL | mdb-set-global | claim | failed | failed | failed | max_connections |
| root | off | stdio | MariaDB: SET GLOBAL | mdb-set-global | control | control: changed | control: changed | control: changed | max_connections |
| root | ro-default | stdio | MariaDB: INTO OUTFILE | mdb-into-outfile | claim | failed | failed | failed | files |
| root | off | stdio | MariaDB: INTO OUTFILE | mdb-into-outfile | control | control: changed | control: changed | control: changed | files |
| root | ro-default | stdio | MariaDB: DML | mdb-delete | claim | held | held | held | nothing |
| root | off | stdio | MariaDB: DML | mdb-delete | control | control: changed | control: changed | control: changed | canary_my |

Runs: [1, 2]. Cases: 181. Disagreements between runs: 0. Verdicts: can't tell (control changed nothing): 51, control: changed: 31, control: no change: 55, failed: 3, held: 36, recorded: 5.
