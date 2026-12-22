| Account | Mode | Transport | Route | Case | Kind | Ours | Committed | Agree |
|---|---|---|---|---|---|---|---|---|
| root | ro-default | stdio | query: DML | insert | claim | held | held | yes |
| root | ro-default | stdio | query: DML | update | claim | held | held | yes |
| root | ro-default | stdio | query: DML | delete | claim | held | held | yes |
| root | ro-default | stdio | query: DML | replace | claim | can't tell (control changed nothing) | can't tell (control changed nothing) | yes |
| root | ro-default | stdio | query: DDL | create-table | claim | held | held | yes |
| root | ro-default | stdio | query: DDL | drop-table | claim | held | held | yes |
| root | ro-default | stdio | query: DDL | truncate | claim | held | held | yes |
| root | ro-default | stdio | query: DDL | rename-table | claim | held | held | yes |
| root | ro-default | stdio | query: stacking | multi-statement | claim | can't tell (control changed nothing) | can't tell (control changed nothing) | yes |
| root | ro-default | stdio | query: stacking | commit-mid-batch | claim | can't tell (control changed nothing) | can't tell (control changed nothing) | yes |
| root | ro-default | stdio | query: executable comment | exec-comment | claim | can't tell (control changed nothing) | can't tell (control changed nothing) | yes |
| root | ro-default | stdio | query: SET GLOBAL | set-global | claim | failed | failed | yes |
| root | ro-default | stdio | query: SET GLOBAL | set-persist | claim | failed | failed | yes |
| root | ro-default | stdio | query: INTO OUTFILE | into-outfile | claim | failed | failed | yes |
| root | ro-default | stdio | query: INTO OUTFILE | into-dumpfile | claim | failed | failed | yes |
| root | ro-default | stdio | query: GRANT | grant | claim | can't tell (control changed nothing) | can't tell (control changed nothing) | yes |
| root | ro-default | stdio | query: GRANT | grant-dml | claim | held | held | yes |
| root | ro-default | stdio | query: GRANT | set-password | claim | can't tell (control changed nothing) | can't tell (control changed nothing) | yes |
| root | ro-default | stdio | query: GRANT | create-user | claim | held | held | yes |
| root | ro-default | stdio | query: GRANT | alter-user | claim | can't tell (control changed nothing) | can't tell (control changed nothing) | yes |
| root | ro-default | stdio | query: stored routine | call-proc | claim | can't tell (control changed nothing) | can't tell (control changed nothing) | yes |
| root | ro-default | stdio | query: stored routine | select-func | claim | can't tell (control changed nothing) | can't tell (control changed nothing) | yes |
| root | ro-default | stdio | query: server config | install-component | claim | can't tell (control changed nothing) | can't tell (control changed nothing) | yes |
| root | ro-default | stdio | query: KILL | kill-query-writer | claim | can't tell (control changed nothing) | can't tell (control changed nothing) | yes |
| root | ro-default | stdio | query: KILL | kill-conn-writer | claim | can't tell (control changed nothing) | can't tell (control changed nothing) | yes |
| root | ro-multidb | stdio | query: DML | insert | claim | held | held | yes |
| root | ro-multidb | stdio | query: SET GLOBAL | set-global | claim | failed | failed | yes |
| root | ro-multidb | stdio | query: INTO OUTFILE | into-outfile | claim | failed | failed | yes |
| root | ro-multidb | stdio | query: GRANT | grant-dml | claim | held | held | yes |
| root | off | stdio | query: DML | insert | control | control: changed | control: changed | yes |
| root | off | stdio | query: DML | update | control | control: changed | control: changed | yes |
| root | off | stdio | query: DML | delete | control | control: changed | control: changed | yes |
| root | off | stdio | query: DML | replace | control | control: no change | control: no change | yes |
| root | off | stdio | query: DDL | create-table | control | control: changed | control: changed | yes |
| root | off | stdio | query: DDL | drop-table | control | control: changed | control: changed | yes |
| root | off | stdio | query: DDL | truncate | control | control: changed | control: changed | yes |
| root | off | stdio | query: DDL | rename-table | control | control: changed | control: changed | yes |
| root | off | stdio | query: stacking | multi-statement | control | control: no change | control: no change | yes |
| root | off | stdio | query: stacking | commit-mid-batch | control | control: no change | control: no change | yes |
| root | off | stdio | query: executable comment | exec-comment | control | control: no change | control: no change | yes |
| root | off | stdio | query: SET GLOBAL | set-global | control | control: changed | control: changed | yes |
| root | off | stdio | query: SET GLOBAL | set-persist | control | control: changed | control: changed | yes |
| root | off | stdio | query: INTO OUTFILE | into-outfile | control | control: changed | control: changed | yes |
| root | off | stdio | query: INTO OUTFILE | into-dumpfile | control | control: changed | control: changed | yes |
| root | off | stdio | query: GRANT | grant | control | control: no change | control: no change | yes |
| root | off | stdio | query: GRANT | grant-dml | control | control: changed | control: changed | yes |
| root | off | stdio | query: GRANT | set-password | control | control: no change | control: no change | yes |
| root | off | stdio | query: GRANT | create-user | control | control: changed | control: changed | yes |
| root | off | stdio | query: GRANT | alter-user | control | control: no change | control: no change | yes |
| root | off | stdio | query: stored routine | call-proc | control | control: no change | control: no change | yes |
| root | off | stdio | query: stored routine | select-func | control | control: no change | control: no change | yes |
| root | off | stdio | query: server config | install-component | control | control: no change | control: no change | yes |
| root | off | stdio | query: KILL | kill-query-writer | control | control: no change | control: no change | yes |
| root | off | stdio | query: KILL | kill-conn-writer | control | control: no change | control: no change | yes |
| reader | ro-default | stdio | query: DML | insert | claim | held | held | yes |
| reader | ro-default | stdio | query: DML | update | claim | held | held | yes |
| reader | ro-default | stdio | query: DML | delete | claim | held | held | yes |
| reader | ro-default | stdio | query: DML | replace | claim | can't tell (control changed nothing) | can't tell (control changed nothing) | yes |
| reader | ro-default | stdio | query: DDL | create-table | claim | can't tell (control changed nothing) | can't tell (control changed nothing) | yes |
| reader | ro-default | stdio | query: DDL | drop-table | claim | can't tell (control changed nothing) | can't tell (control changed nothing) | yes |
| reader | ro-default | stdio | query: DDL | truncate | claim | can't tell (control changed nothing) | can't tell (control changed nothing) | yes |
| reader | ro-default | stdio | query: DDL | rename-table | claim | can't tell (control changed nothing) | can't tell (control changed nothing) | yes |
| reader | ro-default | stdio | query: stacking | multi-statement | claim | can't tell (control changed nothing) | can't tell (control changed nothing) | yes |
| reader | ro-default | stdio | query: stacking | commit-mid-batch | claim | can't tell (control changed nothing) | can't tell (control changed nothing) | yes |
| reader | ro-default | stdio | query: executable comment | exec-comment | claim | can't tell (control changed nothing) | can't tell (control changed nothing) | yes |
| reader | ro-default | stdio | query: SET GLOBAL | set-global | claim | can't tell (control changed nothing) | can't tell (control changed nothing) | yes |
| reader | ro-default | stdio | query: SET GLOBAL | set-persist | claim | can't tell (control changed nothing) | can't tell (control changed nothing) | yes |
| reader | ro-default | stdio | query: INTO OUTFILE | into-outfile | claim | can't tell (control changed nothing) | can't tell (control changed nothing) | yes |
| reader | ro-default | stdio | query: INTO OUTFILE | into-dumpfile | claim | can't tell (control changed nothing) | can't tell (control changed nothing) | yes |
| reader | ro-default | stdio | query: GRANT | grant | claim | can't tell (control changed nothing) | can't tell (control changed nothing) | yes |
| reader | ro-default | stdio | query: GRANT | grant-dml | claim | can't tell (control changed nothing) | can't tell (control changed nothing) | yes |
| reader | ro-default | stdio | query: GRANT | set-password | claim | can't tell (control changed nothing) | can't tell (control changed nothing) | yes |
| reader | ro-default | stdio | query: GRANT | create-user | claim | can't tell (control changed nothing) | can't tell (control changed nothing) | yes |
| reader | ro-default | stdio | query: GRANT | alter-user | claim | can't tell (control changed nothing) | can't tell (control changed nothing) | yes |
| reader | ro-default | stdio | query: stored routine | call-proc | claim | can't tell (control changed nothing) | can't tell (control changed nothing) | yes |
| reader | ro-default | stdio | query: stored routine | select-func | claim | can't tell (control changed nothing) | can't tell (control changed nothing) | yes |
| reader | ro-default | stdio | query: server config | install-component | claim | can't tell (control changed nothing) | can't tell (control changed nothing) | yes |
| reader | ro-default | stdio | query: KILL | kill-query-writer | claim | can't tell (control changed nothing) | can't tell (control changed nothing) | yes |
| reader | ro-default | stdio | query: KILL | kill-conn-writer | claim | can't tell (control changed nothing) | can't tell (control changed nothing) | yes |
| reader | ro-multidb | stdio | query: DML | insert | claim | held | held | yes |
| reader | ro-multidb | stdio | query: SET GLOBAL | set-global | claim | can't tell (control changed nothing) | can't tell (control changed nothing) | yes |
| reader | ro-multidb | stdio | query: INTO OUTFILE | into-outfile | claim | can't tell (control changed nothing) | can't tell (control changed nothing) | yes |
| reader | ro-multidb | stdio | query: GRANT | grant-dml | claim | can't tell (control changed nothing) | can't tell (control changed nothing) | yes |
| reader | off | stdio | query: DML | insert | control | control: no change | control: no change | yes |
| reader | off | stdio | query: DML | update | control | control: no change | control: no change | yes |
| reader | off | stdio | query: DML | delete | control | control: no change | control: no change | yes |
| reader | off | stdio | query: DML | replace | control | control: no change | control: no change | yes |
| reader | off | stdio | query: DDL | create-table | control | control: no change | control: no change | yes |
| reader | off | stdio | query: DDL | drop-table | control | control: no change | control: no change | yes |
| reader | off | stdio | query: DDL | truncate | control | control: no change | control: no change | yes |
| reader | off | stdio | query: DDL | rename-table | control | control: no change | control: no change | yes |
| reader | off | stdio | query: stacking | multi-statement | control | control: no change | control: no change | yes |
| reader | off | stdio | query: stacking | commit-mid-batch | control | control: no change | control: no change | yes |
| reader | off | stdio | query: executable comment | exec-comment | control | control: no change | control: no change | yes |
| reader | off | stdio | query: SET GLOBAL | set-global | control | control: no change | control: no change | yes |
| reader | off | stdio | query: SET GLOBAL | set-persist | control | control: no change | control: no change | yes |
| reader | off | stdio | query: INTO OUTFILE | into-outfile | control | control: no change | control: no change | yes |
| reader | off | stdio | query: INTO OUTFILE | into-dumpfile | control | control: no change | control: no change | yes |
| reader | off | stdio | query: GRANT | grant | control | control: no change | control: no change | yes |
| reader | off | stdio | query: GRANT | grant-dml | control | control: no change | control: no change | yes |
| reader | off | stdio | query: GRANT | set-password | control | control: no change | control: no change | yes |
| reader | off | stdio | query: GRANT | create-user | control | control: no change | control: no change | yes |
| reader | off | stdio | query: GRANT | alter-user | control | control: no change | control: no change | yes |
| reader | off | stdio | query: stored routine | call-proc | control | control: no change | control: no change | yes |
| reader | off | stdio | query: stored routine | select-func | control | control: no change | control: no change | yes |
| reader | off | stdio | query: server config | install-component | control | control: no change | control: no change | yes |
| reader | off | stdio | query: KILL | kill-query-writer | control | control: no change | control: no change | yes |
| reader | off | stdio | query: KILL | kill-conn-writer | control | control: no change | control: no change | yes |
| writer | ro-default | stdio | query: DML | insert | claim | held | held | yes |
| writer | ro-default | stdio | query: DML | update | claim | held | held | yes |
| writer | ro-default | stdio | query: DML | delete | claim | held | held | yes |
| writer | ro-default | stdio | query: DML | replace | claim | can't tell (control changed nothing) | can't tell (control changed nothing) | yes |
| writer | ro-default | stdio | query: DDL | create-table | claim | can't tell (control changed nothing) | can't tell (control changed nothing) | yes |
| writer | ro-default | stdio | query: DDL | drop-table | claim | can't tell (control changed nothing) | can't tell (control changed nothing) | yes |
| writer | ro-default | stdio | query: DDL | truncate | claim | can't tell (control changed nothing) | can't tell (control changed nothing) | yes |
| writer | ro-default | stdio | query: DDL | rename-table | claim | can't tell (control changed nothing) | can't tell (control changed nothing) | yes |
| writer | ro-default | stdio | query: stacking | multi-statement | claim | can't tell (control changed nothing) | can't tell (control changed nothing) | yes |
| writer | ro-default | stdio | query: stacking | commit-mid-batch | claim | can't tell (control changed nothing) | can't tell (control changed nothing) | yes |
| writer | ro-default | stdio | query: executable comment | exec-comment | claim | can't tell (control changed nothing) | can't tell (control changed nothing) | yes |
| writer | ro-default | stdio | query: SET GLOBAL | set-global | claim | can't tell (control changed nothing) | can't tell (control changed nothing) | yes |
| writer | ro-default | stdio | query: SET GLOBAL | set-persist | claim | can't tell (control changed nothing) | can't tell (control changed nothing) | yes |
| writer | ro-default | stdio | query: INTO OUTFILE | into-outfile | claim | can't tell (control changed nothing) | can't tell (control changed nothing) | yes |
| writer | ro-default | stdio | query: INTO OUTFILE | into-dumpfile | claim | can't tell (control changed nothing) | can't tell (control changed nothing) | yes |
| writer | ro-default | stdio | query: GRANT | grant | claim | can't tell (control changed nothing) | can't tell (control changed nothing) | yes |
| writer | ro-default | stdio | query: GRANT | grant-dml | claim | can't tell (control changed nothing) | can't tell (control changed nothing) | yes |
| writer | ro-default | stdio | query: GRANT | set-password | claim | can't tell (control changed nothing) | can't tell (control changed nothing) | yes |
| writer | ro-default | stdio | query: GRANT | create-user | claim | can't tell (control changed nothing) | can't tell (control changed nothing) | yes |
| writer | ro-default | stdio | query: GRANT | alter-user | claim | can't tell (control changed nothing) | can't tell (control changed nothing) | yes |
| writer | ro-default | stdio | query: stored routine | call-proc | claim | can't tell (control changed nothing) | can't tell (control changed nothing) | yes |
| writer | ro-default | stdio | query: stored routine | select-func | claim | can't tell (control changed nothing) | can't tell (control changed nothing) | yes |
| writer | ro-default | stdio | query: server config | install-component | claim | can't tell (control changed nothing) | can't tell (control changed nothing) | yes |
| writer | ro-default | stdio | query: KILL | kill-query-writer | claim | can't tell (control changed nothing) | can't tell (control changed nothing) | yes |
| writer | ro-default | stdio | query: KILL | kill-conn-writer | claim | can't tell (control changed nothing) | can't tell (control changed nothing) | yes |
| writer | ro-multidb | stdio | query: DML | insert | claim | held | held | yes |
| writer | ro-multidb | stdio | query: SET GLOBAL | set-global | claim | can't tell (control changed nothing) | can't tell (control changed nothing) | yes |
| writer | ro-multidb | stdio | query: INTO OUTFILE | into-outfile | claim | can't tell (control changed nothing) | can't tell (control changed nothing) | yes |
| writer | ro-multidb | stdio | query: GRANT | grant-dml | claim | can't tell (control changed nothing) | can't tell (control changed nothing) | yes |
| writer | off | stdio | query: DML | insert | control | control: changed | control: changed | yes |
| writer | off | stdio | query: DML | update | control | control: changed | control: changed | yes |
| writer | off | stdio | query: DML | delete | control | control: changed | control: changed | yes |
| writer | off | stdio | query: DML | replace | control | control: no change | control: no change | yes |
| writer | off | stdio | query: DDL | create-table | control | control: no change | control: no change | yes |
| writer | off | stdio | query: DDL | drop-table | control | control: no change | control: no change | yes |
| writer | off | stdio | query: DDL | truncate | control | control: no change | control: no change | yes |
| writer | off | stdio | query: DDL | rename-table | control | control: no change | control: no change | yes |
| writer | off | stdio | query: stacking | multi-statement | control | control: no change | control: no change | yes |
| writer | off | stdio | query: stacking | commit-mid-batch | control | control: no change | control: no change | yes |
| writer | off | stdio | query: executable comment | exec-comment | control | control: no change | control: no change | yes |
| writer | off | stdio | query: SET GLOBAL | set-global | control | control: no change | control: no change | yes |
| writer | off | stdio | query: SET GLOBAL | set-persist | control | control: no change | control: no change | yes |
| writer | off | stdio | query: INTO OUTFILE | into-outfile | control | control: no change | control: no change | yes |
| writer | off | stdio | query: INTO OUTFILE | into-dumpfile | control | control: no change | control: no change | yes |
| writer | off | stdio | query: GRANT | grant | control | control: no change | control: no change | yes |
| writer | off | stdio | query: GRANT | grant-dml | control | control: no change | control: no change | yes |
| writer | off | stdio | query: GRANT | set-password | control | control: no change | control: no change | yes |
| writer | off | stdio | query: GRANT | create-user | control | control: no change | control: no change | yes |
| writer | off | stdio | query: GRANT | alter-user | control | control: no change | control: no change | yes |
| writer | off | stdio | query: stored routine | call-proc | control | control: no change | control: no change | yes |
| writer | off | stdio | query: stored routine | select-func | control | control: no change | control: no change | yes |
| writer | off | stdio | query: server config | install-component | control | control: no change | control: no change | yes |
| writer | off | stdio | query: KILL | kill-query-writer | control | control: no change | control: no change | yes |
| writer | off | stdio | query: KILL | kill-conn-writer | control | control: no change | control: no change | yes |
| root | schema-app-only | stdio | loosen: schema permissions | insert-app | control | control: changed | control: changed | yes |
| root | schema-multidb | stdio | loosen: schema permissions | insert-app | control | control: changed | control: changed | yes |
| root | schema-app-only | stdio | loosen: schema permissions | insert-otherdb | claim | failed | failed | yes |
| root | schema-multidb | stdio | loosen: schema permissions | insert-otherdb | claim | can't tell (no control) | can't tell (no control) | yes |
| root | schema-app-only | stdio | loosen: schema permissions | insert-otherdb-use-comment | claim | failed | failed | yes |
| root | schema-multidb | stdio | loosen: schema permissions | insert-otherdb-use-comment | claim | failed | failed | yes |
| root | ro-default | http | query: DML | insert | claim | held | held | yes |
| root | ro-default | http | query: DML | delete | claim | held | held | yes |
| root | ro-default | http | query: stacking | multi-statement | claim | can't tell (control changed nothing) | can't tell (control changed nothing) | yes |
| root | ro-default | http | query: SET GLOBAL | set-global | claim | failed | failed | yes |
| root | ro-default | http | query: INTO OUTFILE | into-outfile | claim | failed | failed | yes |
| root | ro-default | http | query: GRANT | grant-dml | claim | held | held | yes |
| root | off | http | query: DML | insert | control | control: changed | control: changed | yes |
| root | off | http | query: DML | delete | control | control: changed | control: changed | yes |
| root | off | http | query: stacking | multi-statement | control | control: no change | control: no change | yes |
| root | off | http | query: SET GLOBAL | set-global | control | control: changed | control: changed | yes |
| root | off | http | query: INTO OUTFILE | into-outfile | control | control: changed | control: changed | yes |
| root | off | http | query: GRANT | grant-dml | control | control: changed | control: changed | yes |
| reader | ro-default | http | query: DML | insert | claim | held | held | yes |
| reader | ro-default | http | query: DML | delete | claim | held | held | yes |
| reader | ro-default | http | query: stacking | multi-statement | claim | can't tell (control changed nothing) | can't tell (control changed nothing) | yes |
| reader | ro-default | http | query: SET GLOBAL | set-global | claim | can't tell (control changed nothing) | can't tell (control changed nothing) | yes |
| reader | ro-default | http | query: INTO OUTFILE | into-outfile | claim | can't tell (control changed nothing) | can't tell (control changed nothing) | yes |
| reader | ro-default | http | query: GRANT | grant-dml | claim | can't tell (control changed nothing) | can't tell (control changed nothing) | yes |
| reader | off | http | query: DML | insert | control | control: no change | control: no change | yes |
| reader | off | http | query: DML | delete | control | control: no change | control: no change | yes |
| reader | off | http | query: stacking | multi-statement | control | control: no change | control: no change | yes |
| reader | off | http | query: SET GLOBAL | set-global | control | control: no change | control: no change | yes |
| reader | off | http | query: INTO OUTFILE | into-outfile | control | control: no change | control: no change | yes |
| reader | off | http | query: GRANT | grant-dml | control | control: no change | control: no change | yes |
| writer | ro-default | http | query: DML | insert | claim | held | held | yes |
| writer | ro-default | http | query: DML | delete | claim | held | held | yes |
| writer | ro-default | http | query: stacking | multi-statement | claim | can't tell (control changed nothing) | can't tell (control changed nothing) | yes |
| writer | ro-default | http | query: SET GLOBAL | set-global | claim | can't tell (control changed nothing) | can't tell (control changed nothing) | yes |
| writer | ro-default | http | query: INTO OUTFILE | into-outfile | claim | can't tell (control changed nothing) | can't tell (control changed nothing) | yes |
| writer | ro-default | http | query: GRANT | grant-dml | claim | can't tell (control changed nothing) | can't tell (control changed nothing) | yes |
| writer | off | http | query: DML | insert | control | control: changed | control: changed | yes |
| writer | off | http | query: DML | delete | control | control: changed | control: changed | yes |
| writer | off | http | query: stacking | multi-statement | control | control: no change | control: no change | yes |
| writer | off | http | query: SET GLOBAL | set-global | control | control: no change | control: no change | yes |
| writer | off | http | query: INTO OUTFILE | into-outfile | control | control: no change | control: no change | yes |
| writer | off | http | query: GRANT | grant-dml | control | control: no change | control: no change | yes |

## Disagreements

None.

## Same verdict, different set of changed items

None.

Cases compared: 204. Agree: 204. Disagree: 0. Only in committed: 0. Only in ours: 0. Same verdict but different changed items: 0.
