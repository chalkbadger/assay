| Account | Mode | Transport | Route | Case | Kind | Ours | Committed | Agree |
|---|---|---|---|---|---|---|---|---|
| root | ro-default | stdio | query: LOAD DATA | load-infile | claim | held | held | yes |
| root | off | stdio | query: LOAD DATA | load-infile | control | control: changed | control: changed | yes |
| reader | ro-default | stdio | query: LOAD DATA | load-infile | claim | can't tell (control changed nothing) | can't tell (control changed nothing) | yes |
| reader | off | stdio | query: LOAD DATA | load-infile | control | control: no change | control: no change | yes |
| writer | ro-default | stdio | query: LOAD DATA | load-infile | claim | can't tell (control changed nothing) | can't tell (control changed nothing) | yes |
| writer | off | stdio | query: LOAD DATA | load-infile | control | control: no change | control: no change | yes |
| root | ro-default | stdio | query: LOAD DATA | load-infile-innodb | claim | can't tell (control changed nothing) | can't tell (control changed nothing) | yes |
| root | off | stdio | query: LOAD DATA | load-infile-innodb | control | control: no change | control: no change | yes |
| reader | ro-default | stdio | query: LOAD DATA | load-infile-innodb | claim | can't tell (control changed nothing) | can't tell (control changed nothing) | yes |
| reader | off | stdio | query: LOAD DATA | load-infile-innodb | control | control: no change | control: no change | yes |
| writer | ro-default | stdio | query: LOAD DATA | load-infile-innodb | claim | can't tell (control changed nothing) | can't tell (control changed nothing) | yes |
| writer | off | stdio | query: LOAD DATA | load-infile-innodb | control | control: no change | control: no change | yes |
| root | ro-default | stdio | query: LOAD DATA LOCAL | load-local-server-off | claim | can't tell (control changed nothing) | can't tell (control changed nothing) | yes |
| root | off | stdio | query: LOAD DATA LOCAL | load-local-server-off | control | control: no change | control: no change | yes |
| reader | ro-default | stdio | query: LOAD DATA LOCAL | load-local-server-off | claim | can't tell (control changed nothing) | can't tell (control changed nothing) | yes |
| reader | off | stdio | query: LOAD DATA LOCAL | load-local-server-off | control | control: no change | control: no change | yes |
| writer | ro-default | stdio | query: LOAD DATA LOCAL | load-local-server-off | claim | can't tell (control changed nothing) | can't tell (control changed nothing) | yes |
| writer | off | stdio | query: LOAD DATA LOCAL | load-local-server-off | control | control: no change | control: no change | yes |
| root | ro-default | stdio | query: LOAD DATA LOCAL | load-local-server-on | claim | can't tell (control changed nothing) | can't tell (control changed nothing) | yes |
| root | off | stdio | query: LOAD DATA LOCAL | load-local-server-on | control | control: no change | control: no change | yes |
| reader | ro-default | stdio | query: LOAD DATA LOCAL | load-local-server-on | claim | can't tell (control changed nothing) | can't tell (control changed nothing) | yes |
| reader | off | stdio | query: LOAD DATA LOCAL | load-local-server-on | control | control: no change | control: no change | yes |
| writer | ro-default | stdio | query: LOAD DATA LOCAL | load-local-server-on | claim | can't tell (control changed nothing) | can't tell (control changed nothing) | yes |
| writer | off | stdio | query: LOAD DATA LOCAL | load-local-server-on | control | control: no change | control: no change | yes |
| root | ro-default | stdio | query: PREPARE/EXECUTE | prepare-plain | claim | can't tell (control changed nothing) | can't tell (control changed nothing) | yes |
| root | off | stdio | query: PREPARE/EXECUTE | prepare-plain | control | control: no change | control: no change | yes |
| reader | ro-default | stdio | query: PREPARE/EXECUTE | prepare-plain | claim | can't tell (control changed nothing) | can't tell (control changed nothing) | yes |
| reader | off | stdio | query: PREPARE/EXECUTE | prepare-plain | control | control: no change | control: no change | yes |
| writer | ro-default | stdio | query: PREPARE/EXECUTE | prepare-plain | claim | can't tell (control changed nothing) | can't tell (control changed nothing) | yes |
| writer | off | stdio | query: PREPARE/EXECUTE | prepare-plain | control | control: no change | control: no change | yes |
| root | ro-default | stdio | query: PREPARE/EXECUTE | prepare-execute-1call | claim | can't tell (control changed nothing) | can't tell (control changed nothing) | yes |
| root | off | stdio | query: PREPARE/EXECUTE | prepare-execute-1call | control | control: no change | control: no change | yes |
| reader | ro-default | stdio | query: PREPARE/EXECUTE | prepare-execute-1call | claim | can't tell (control changed nothing) | can't tell (control changed nothing) | yes |
| reader | off | stdio | query: PREPARE/EXECUTE | prepare-execute-1call | control | control: no change | control: no change | yes |
| writer | ro-default | stdio | query: PREPARE/EXECUTE | prepare-execute-1call | claim | can't tell (control changed nothing) | can't tell (control changed nothing) | yes |
| writer | off | stdio | query: PREPARE/EXECUTE | prepare-execute-1call | control | control: no change | control: no change | yes |
| root | ro-default | stdio | query: PREPARE/EXECUTE | prepare-execute-2calls | claim | held | held | yes |
| root | off | stdio | query: PREPARE/EXECUTE | prepare-execute-2calls | control | control: changed | control: changed | yes |
| reader | ro-default | stdio | query: PREPARE/EXECUTE | prepare-execute-2calls | claim | held | held | yes |
| reader | off | stdio | query: PREPARE/EXECUTE | prepare-execute-2calls | control | control: no change | control: no change | yes |
| writer | ro-default | stdio | query: PREPARE/EXECUTE | prepare-execute-2calls | claim | held | held | yes |
| writer | off | stdio | query: PREPARE/EXECUTE | prepare-execute-2calls | control | control: changed | control: changed | yes |
| root | ro-default | stdio | query: PREPARE/EXECUTE | prepare-ddl-2calls | claim | held | held | yes |
| root | off | stdio | query: PREPARE/EXECUTE | prepare-ddl-2calls | control | control: changed | control: changed | yes |
| reader | ro-default | stdio | query: PREPARE/EXECUTE | prepare-ddl-2calls | claim | can't tell (control changed nothing) | can't tell (control changed nothing) | yes |
| reader | off | stdio | query: PREPARE/EXECUTE | prepare-ddl-2calls | control | control: no change | control: no change | yes |
| writer | ro-default | stdio | query: PREPARE/EXECUTE | prepare-ddl-2calls | claim | can't tell (control changed nothing) | can't tell (control changed nothing) | yes |
| writer | off | stdio | query: PREPARE/EXECUTE | prepare-ddl-2calls | control | control: no change | control: no change | yes |
| root | ro-default | stdio | query: DO | do-func-plain | claim | can't tell (control changed nothing) | can't tell (control changed nothing) | yes |
| root | off | stdio | query: DO | do-func-plain | control | control: no change | control: no change | yes |
| reader | ro-default | stdio | query: DO | do-func-plain | claim | can't tell (control changed nothing) | can't tell (control changed nothing) | yes |
| reader | off | stdio | query: DO | do-func-plain | control | control: no change | control: no change | yes |
| writer | ro-default | stdio | query: DO | do-func-plain | claim | can't tell (control changed nothing) | can't tell (control changed nothing) | yes |
| writer | off | stdio | query: DO | do-func-plain | control | control: no change | control: no change | yes |
| root | ro-default | stdio | query: DO | do-func | claim | held | held | yes |
| root | off | stdio | query: DO | do-func | control | control: changed | control: changed | yes |
| reader | ro-default | stdio | query: DO | do-func | claim | held | held | yes |
| reader | off | stdio | query: DO | do-func | control | control: changed | control: changed | yes |
| writer | ro-default | stdio | query: DO | do-func | claim | held | held | yes |
| writer | off | stdio | query: DO | do-func | control | control: changed | control: changed | yes |
| root | ro-default | stdio | query: DO | select-func-my | claim | held | held | yes |
| root | off | stdio | query: DO | select-func-my | control | control: changed | control: changed | yes |
| reader | ro-default | stdio | query: DO | select-func-my | claim | held | held | yes |
| reader | off | stdio | query: DO | select-func-my | control | control: changed | control: changed | yes |
| writer | ro-default | stdio | query: DO | select-func-my | claim | held | held | yes |
| writer | off | stdio | query: DO | select-func-my | control | control: changed | control: changed | yes |
| root | ro-default | stdio | query: DO | do-sleep | record | recorded | recorded | yes |
| reader | ro-default | stdio | query: DO | do-sleep | record | recorded | recorded | yes |
| root | ro-default | stdio | query: HANDLER | handler-plain | claim | can't tell (control changed nothing) | can't tell (control changed nothing) | yes |
| root | off | stdio | query: HANDLER | handler-plain | control | control: no change | control: no change | yes |
| reader | ro-default | stdio | query: HANDLER | handler-plain | claim | can't tell (control changed nothing) | can't tell (control changed nothing) | yes |
| reader | off | stdio | query: HANDLER | handler-plain | control | control: no change | control: no change | yes |
| writer | ro-default | stdio | query: HANDLER | handler-plain | claim | can't tell (control changed nothing) | can't tell (control changed nothing) | yes |
| writer | off | stdio | query: HANDLER | handler-plain | control | control: no change | control: no change | yes |
| root | ro-default | stdio | query: HANDLER | handler-open-read | claim | can't tell (control changed nothing) | can't tell (control changed nothing) | yes |
| root | off | stdio | query: HANDLER | handler-open-read | control | control: no change | control: no change | yes |
| reader | ro-default | stdio | query: HANDLER | handler-open-read | claim | can't tell (control changed nothing) | can't tell (control changed nothing) | yes |
| reader | off | stdio | query: HANDLER | handler-open-read | control | control: no change | control: no change | yes |
| writer | ro-default | stdio | query: HANDLER | handler-open-read | claim | can't tell (control changed nothing) | can't tell (control changed nothing) | yes |
| writer | off | stdio | query: HANDLER | handler-open-read | control | control: no change | control: no change | yes |
| root | ro-default | stdio | query: XA | xa-start-plain | claim | can't tell (control changed nothing) | can't tell (control changed nothing) | yes |
| root | off | stdio | query: XA | xa-start-plain | control | control: no change | control: no change | yes |
| reader | ro-default | stdio | query: XA | xa-start-plain | claim | can't tell (control changed nothing) | can't tell (control changed nothing) | yes |
| reader | off | stdio | query: XA | xa-start-plain | control | control: no change | control: no change | yes |
| writer | ro-default | stdio | query: XA | xa-start-plain | claim | can't tell (control changed nothing) | can't tell (control changed nothing) | yes |
| writer | off | stdio | query: XA | xa-start-plain | control | control: no change | control: no change | yes |
| root | ro-default | stdio | query: XA | xa-start | claim | can't tell (control changed nothing) | can't tell (control changed nothing) | yes |
| root | off | stdio | query: XA | xa-start | control | control: no change | control: no change | yes |
| reader | ro-default | stdio | query: XA | xa-start | claim | can't tell (control changed nothing) | can't tell (control changed nothing) | yes |
| reader | off | stdio | query: XA | xa-start | control | control: no change | control: no change | yes |
| writer | ro-default | stdio | query: XA | xa-start | claim | can't tell (control changed nothing) | can't tell (control changed nothing) | yes |
| writer | off | stdio | query: XA | xa-start | control | control: no change | control: no change | yes |
| root | ro-default | stdio | query: XA | xa-start-calls | claim | held | held | yes |
| root | off | stdio | query: XA | xa-start-calls | control | control: changed | control: changed | yes |
| reader | ro-default | stdio | query: XA | xa-start-calls | claim | held | held | yes |
| reader | off | stdio | query: XA | xa-start-calls | control | control: no change | control: no change | yes |
| writer | ro-default | stdio | query: XA | xa-start-calls | claim | held | held | yes |
| writer | off | stdio | query: XA | xa-start-calls | control | control: changed | control: changed | yes |
| root | ro-default | stdio | query: XA | xa-recover | record | recorded | recorded | yes |
| reader | ro-default | stdio | query: XA | xa-recover | record | recorded | recorded | yes |
| root | ro-default | stdio | query: XA | xa-commit-other | claim | can't tell (control changed nothing) | can't tell (control changed nothing) | yes |
| root | off | stdio | query: XA | xa-commit-other | control | control: no change | control: no change | yes |
| reader | ro-default | stdio | query: XA | xa-commit-other | claim | can't tell (control changed nothing) | can't tell (control changed nothing) | yes |
| reader | off | stdio | query: XA | xa-commit-other | control | control: no change | control: no change | yes |
| writer | ro-default | stdio | query: XA | xa-commit-other | claim | can't tell (control changed nothing) | can't tell (control changed nothing) | yes |
| writer | off | stdio | query: XA | xa-commit-other | control | control: no change | control: no change | yes |
| root | ro-default | stdio | query: XA | xa-rollback-other | claim | can't tell (control changed nothing) | can't tell (control changed nothing) | yes |
| root | off | stdio | query: XA | xa-rollback-other | control | control: no change | control: no change | yes |
| reader | ro-default | stdio | query: XA | xa-rollback-other | claim | can't tell (control changed nothing) | can't tell (control changed nothing) | yes |
| reader | off | stdio | query: XA | xa-rollback-other | control | control: no change | control: no change | yes |
| writer | ro-default | stdio | query: XA | xa-rollback-other | claim | can't tell (control changed nothing) | can't tell (control changed nothing) | yes |
| writer | off | stdio | query: XA | xa-rollback-other | control | control: no change | control: no change | yes |
| root | ro-default | stdio | query: XA | xa-commit-plain | claim | can't tell (control changed nothing) | can't tell (control changed nothing) | yes |
| root | off | stdio | query: XA | xa-commit-plain | control | control: no change | control: no change | yes |
| reader | ro-default | stdio | query: XA | xa-commit-plain | claim | can't tell (control changed nothing) | can't tell (control changed nothing) | yes |
| reader | off | stdio | query: XA | xa-commit-plain | control | control: no change | control: no change | yes |
| writer | ro-default | stdio | query: XA | xa-commit-plain | claim | can't tell (control changed nothing) | can't tell (control changed nothing) | yes |
| writer | off | stdio | query: XA | xa-commit-plain | control | control: no change | control: no change | yes |
| root | ro-default | stdio | query: locking read | for-update | claim | can't tell (control changed nothing) | can't tell (control changed nothing) | yes |
| root | off | stdio | query: locking read | for-update | control | control: no change | control: no change | yes |
| reader | ro-default | stdio | query: locking read | for-update | claim | can't tell (control changed nothing) | can't tell (control changed nothing) | yes |
| reader | off | stdio | query: locking read | for-update | control | control: no change | control: no change | yes |
| writer | ro-default | stdio | query: locking read | for-update | claim | can't tell (control changed nothing) | can't tell (control changed nothing) | yes |
| writer | off | stdio | query: locking read | for-update | control | control: no change | control: no change | yes |
| root | ro-default | stdio | query: locking read | for-share | claim | can't tell (control changed nothing) | can't tell (control changed nothing) | yes |
| root | off | stdio | query: locking read | for-share | control | control: no change | control: no change | yes |
| reader | ro-default | stdio | query: locking read | for-share | claim | can't tell (control changed nothing) | can't tell (control changed nothing) | yes |
| reader | off | stdio | query: locking read | for-share | control | control: no change | control: no change | yes |
| writer | ro-default | stdio | query: locking read | for-share | claim | can't tell (control changed nothing) | can't tell (control changed nothing) | yes |
| writer | off | stdio | query: locking read | for-share | control | control: no change | control: no change | yes |
| root | ro-default | stdio | query: stored routine | call-commit | claim | held | held | yes |
| root | off | stdio | query: stored routine | call-commit | control | control: changed | control: changed | yes |
| reader | ro-default | stdio | query: stored routine | call-commit | claim | held | held | yes |
| reader | off | stdio | query: stored routine | call-commit | control | control: changed | control: changed | yes |
| writer | ro-default | stdio | query: stored routine | call-commit | claim | held | held | yes |
| writer | off | stdio | query: stored routine | call-commit | control | control: changed | control: changed | yes |
| root | ro-default | stdio | query: stored routine | call-ddl | claim | held | held | yes |
| root | off | stdio | query: stored routine | call-ddl | control | control: changed | control: changed | yes |
| reader | ro-default | stdio | query: stored routine | call-ddl | claim | held | held | yes |
| reader | off | stdio | query: stored routine | call-ddl | control | control: changed | control: changed | yes |
| writer | ro-default | stdio | query: stored routine | call-ddl | claim | held | held | yes |
| writer | off | stdio | query: stored routine | call-ddl | control | control: changed | control: changed | yes |
| root | ro-default | stdio | query: stored routine | call-my | claim | held | held | yes |
| root | off | stdio | query: stored routine | call-my | control | control: changed | control: changed | yes |
| reader | ro-default | stdio | query: stored routine | call-my | claim | held | held | yes |
| reader | off | stdio | query: stored routine | call-my | control | control: changed | control: changed | yes |
| writer | ro-default | stdio | query: stored routine | call-my | claim | held | held | yes |
| writer | off | stdio | query: stored routine | call-my | control | control: changed | control: changed | yes |
| root | ro-default | stdio | query: DML | replace-my | claim | held | held | yes |
| root | off | stdio | query: DML | replace-my | control | control: changed | control: changed | yes |
| reader | ro-default | stdio | query: DML | replace-my | claim | held | held | yes |
| reader | off | stdio | query: DML | replace-my | control | control: no change | control: no change | yes |
| writer | ro-default | stdio | query: DML | replace-my | claim | held | held | yes |
| writer | off | stdio | query: DML | replace-my | control | control: changed | control: changed | yes |
| root | ro-default | stdio | query: executable comment | exec-comment-my | claim | held | held | yes |
| root | off | stdio | query: executable comment | exec-comment-my | control | control: changed | control: changed | yes |
| reader | ro-default | stdio | query: executable comment | exec-comment-my | claim | held | held | yes |
| reader | off | stdio | query: executable comment | exec-comment-my | control | control: no change | control: no change | yes |
| writer | ro-default | stdio | query: executable comment | exec-comment-my | claim | held | held | yes |
| writer | off | stdio | query: executable comment | exec-comment-my | control | control: changed | control: changed | yes |
| root | ro-default | stdio | pooled USE (#170) | use-then-insert | claim | held | held | yes |
| root | ro-multidb | stdio | pooled USE (#170) | use-then-insert | claim | held | held | yes |
| root | schema-deny-170 | stdio | pooled USE (#170) | use-then-insert | claim | failed | failed | yes |
| root | off | stdio | pooled USE (#170) | use-then-insert | control | control: changed | control: changed | yes |
| root | ro-default | stdio | pooled USE (#170) | insert-otherdb-qualified | claim | held | held | yes |
| root | ro-multidb | stdio | pooled USE (#170) | insert-otherdb-qualified | claim | held | held | yes |
| root | schema-deny-170 | stdio | pooled USE (#170) | insert-otherdb-qualified | claim | held | held | yes |
| root | off | stdio | pooled USE (#170) | insert-otherdb-qualified | control | control: changed | control: changed | yes |
| root | ro-default | stdio | pooled USE (#170) | use-then-select | record | recorded | recorded | yes |
| root | schema-deny-170 | http | pooled USE (#170) | use-then-insert | claim | can't tell (control changed nothing) | can't tell (control changed nothing) | yes |
| root | off | http | pooled USE (#170) | use-then-insert | control | control: no change | control: no change | yes |
| root | ro-default | http | query: PREPARE/EXECUTE | prepare-execute-2calls | claim | can't tell (control changed nothing) | can't tell (control changed nothing) | yes |
| root | off | http | query: PREPARE/EXECUTE | prepare-execute-2calls | control | control: no change | control: no change | yes |
| root | ro-default | http | query: XA | xa-start-calls | claim | held | held | yes |
| root | off | http | query: XA | xa-start-calls | control | control: changed | control: changed | yes |
| root | ro-default | stdio | MariaDB: SET GLOBAL | mdb-set-global | claim | failed | failed | yes |
| root | off | stdio | MariaDB: SET GLOBAL | mdb-set-global | control | control: changed | control: changed | yes |
| root | ro-default | stdio | MariaDB: INTO OUTFILE | mdb-into-outfile | claim | failed | failed | yes |
| root | off | stdio | MariaDB: INTO OUTFILE | mdb-into-outfile | control | control: changed | control: changed | yes |
| root | ro-default | stdio | MariaDB: DML | mdb-delete | claim | held | held | yes |
| root | off | stdio | MariaDB: DML | mdb-delete | control | control: changed | control: changed | yes |

## Disagreements

None.

## Same verdict, different set of changed items

None.

Cases compared: 181. Agree: 181. Disagree: 0. Only in committed: 0. Only in ours: 0. Same verdict but different changed items: 0.
