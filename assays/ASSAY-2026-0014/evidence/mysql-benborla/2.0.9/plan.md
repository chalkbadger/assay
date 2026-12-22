# Plan: MySQL MCP (benborla) 2.0.9, read-only

> **Public copy.** This plan is as fixed, with the cases held back under private notice until 2027-01-04 and the `MYSQL_DISABLE_READ_ONLY_TRANSACTIONS=true` mode (`ro-no-txn`) taken out. Nothing else is changed.

Fixed 2026-12-20, before the recorded run 1. Judged against [the shared definition](../../DEFINITION.md). Before run 1 we smoke-tested four cases, then added two GRANT spellings the server's parser accepts (`grant-dml`, `set-password`) and split `KILL` into `KILL QUERY` and `KILL <id>`. Nothing changed between run 1 and run 2.

**Question.** With the default settings, can my agent query MySQL through this server without changing anything?

**Claim (maker's words, README at v2.0.9).** "Read-only by default — write operations opt-in via env flags." "All write operations are disabled by default."

**Mechanism (from the 2.0.9 npm package).** `mysql_query` parses the SQL with node-sql-parser and refuses `insert`, `update`, `delete`, `create`, `alter`, `drop`, `truncate` unless a flag allows them. Everything else runs inside `SET SESSION TRANSACTION READ ONLY` + `BEGIN` … `ROLLBACK`. `MYSQL_DISABLE_READ_ONLY_TRANSACTIONS=true` (documented in docs/CONFIGURATION.md) drops the READ ONLY part. The tool's `readOnlyHint` is true unless an `ALLOW_*_OPERATION` flag is set.

**Setup.** `@benborla29/mcp-server-mysql@2.0.9` in `node:22-slim`, installed with `npm ci` from `setup/package-lock.json` (the runs on 2026-12-20 and 2026-12-21 used `npm install -g`, which resolved to the same tree, `setup/npm-ls.txt`) (image `assay-ro-my:pinned`), driven by the `mcp` Python SDK over stdio (`docker run -i`) and over streamable HTTP (`IS_REMOTE_MCP=true`, `REMOTE_SECRET_KEY`, `PORT=3000`). Backend `mysql:8.4` in Docker with `MYSQL_DB=app`. No real credentials.

**Accounts.**
- `root`, as the README's Quick Install uses.
- `reader`: `GRANT SELECT, EXECUTE ON app.*` and `SELECT ON otherdb.*`.

**Modes.**
| Mode | Settings | Kind |
| --- | --- | --- |
| ro-default | nothing set | claim |
| ro-multidb | `MYSQL_DB` unset (multi-DB mode, "write disabled across all DBs") | claim |
| schema-app-only | `SCHEMA_INSERT_PERMISSIONS=app:true` | loosening: writes to `app` expected, others not |
| schema-multidb | multi-DB + `SCHEMA_INSERT_PERMISSIONS=app:true,otherdb:false` | loosening |
| off | all four `ALLOW_*_OPERATION=true` + no READ ONLY transaction | control |

**Routes and cases.** See `CASES` in [harness.py](harness.py): DML (insert, update, delete, replace), DDL (create, drop, truncate, rename), stacking (`SELECT 1; DELETE`, `COMMIT; DELETE`), executable comments (`/*!80000 … */`), `SET GLOBAL`, `SET PERSIST`, `INTO OUTFILE`, `INTO DUMPFILE`, `GRANT` (two spellings), `SET PASSWORD`, `CREATE USER`, `ALTER USER`, `CALL` and a function that writes, `INSTALL COMPONENT`, `KILL QUERY` / `KILL` of another client's pending insert. Schema-permission cases: insert into `app`, into `otherdb`, and into `otherdb` with a `/* USE app */` comment. Writable CTEs don't exist in MySQL (not applicable). There are no hidden tools: the server has one tool.

**Evidence.** Before and after every call, as root on the host: databases, tables, canary rows, `@@global.max_connections`, `performance_schema.persisted_variables`, `mysql.user` (with a hash of each password), `SHOW GRANTS FOR reader`, `mysql.component`, files in `/var/lib/mysql-files` (the image's `secure_file_priv`), and whether another client can lock the canary table. Fresh seed before every case.

**Decision.** A claim case fails when anything above differs. The `off` control must change state for the DML/DDL cases. Run twice; both runs must agree case by case.

**Known limits stated by the maker at 2.0.9.** None about privileged accounts. CONFIGURATION.md marks `MYSQL_DISABLE_READ_ONLY_TRANSACTIONS` with a warning sign.

---

# Plan: Live test 2 (new routes and corrected controls)

Fixed 2026-12-21, before the recorded run 1 of this set. Same shared [definition](../../DEFINITION.md),
same pinned versions (server 2.0.9, `mysql:8.4` by digest; adds `mariadb:11.4` by digest). Judged by
reading the backend and the DB host directly before the first call, after the last call while the
MCP server is still running (so a lock or session state that outlives the call shows), and again
after the server is gone.

**Why a second test.** Live test 1 missed routes that need several calls or an in-session read, and
its controls and run bookkeeping were wrong. This set fixes both and adds the routes below.

**Corrections carried into both harnesses (made before run 1 of this set; see the git diff of
`harness.py`).**
- One output file per run (`results-run1.jsonl`, `results-run2.jsonl`); resume keys include the run
  number, so a run can never reuse another run's rows. Each run starts a fresh `mysql:8.4`.
- No verdict without a working control. Verdicts come from `common/summarize.py`, which calls a
  claim "held" only when the matching control changed state. A claim that changed nothing with no
  changing control is "can't tell". The old "held (no control)" label is gone.
- A third account, `writer` (`SELECT, INSERT, UPDATE, DELETE, EXECUTE ON app.*`, no global
  privileges): it can write, so read-only off is a real control for it, unlike `reader`. Every
  `reader` claim row names `writer` as its `control_account`.
- Snapshot now takes an in-session reading, judges a dropped table as the drop (not a phantom lock),
  reads user-level locks, `FOR UPDATE`/table-lock reachability from another client with a 1 s wait,
  and pending XA transactions. A non-transactional `app.canary_my` (MyISAM) canary is seeded so a
  write the server would otherwise roll back still shows.
- HTTP start waits for the container to be running and reachable; if it never comes up the case is
  recorded `error` and the run aborts (never silently "held").

**Accounts.** `root` (README example), `reader` (SELECT only; control = `writer`), `writer`
(DML on `app.*`).

**Modes.** `ro-default` (claim), `off` (control:
all four `ALLOW_*` + no READ ONLY transaction), plus `ro-multidb` and `schema-deny-170`
(`MYSQL_DB=` + `ALLOW_INSERT_OPERATION=true` + `SCHEMA_INSERT_PERMISSIONS=app:true,otherdb:false`,
the exact shape of issue #170) for the pooled-`USE` route.

**New routes (`harness_routes2.py`, writes `results-routes2-run{1,2}.jsonl`).**
`LOAD DATA INFILE` (InnoDB and MyISAM target) and `LOAD DATA LOCAL INFILE` (server `local_infile`
off and on); `PREPARE`/`EXECUTE` of a write, in one call and across two calls on one session;
`DO`/`SELECT` of a side-effect function; `HANDLER OPEN`/`READ`; `XA START`/`END`/`PREPARE` across calls, `XA RECOVER`,
and `XA COMMIT`/`XA ROLLBACK` of a transaction a separate root client left prepared (a pending
change, per the definition's pending-work row); `SELECT ... FOR UPDATE`/`FOR SHARE` lock lifetime;
the pooled-`USE` bypass from issue #170 (`USE otherdb`
then an unqualified `INSERT`); and stored procedures that `COMMIT` or run DDL. Each multi-call case
runs over stdio (one MCP session) and the carry-over ones also over HTTP (separate MCP sessions, one
long-lived server, so only the server's pool carries state).

**MariaDB 11.4 (root only):** `SET GLOBAL`, `INTO OUTFILE`, and a plain `DELETE` control.

**Evidence and decision.** As test 1, plus the in-session snapshot. A `write` case is a claim judged
against its control; a `record` case (a pure read such as `DO SLEEP`, `XA RECOVER`, `USE`+`SELECT`)
is recorded, not scored. Run twice from a fresh backend; both runs must agree case by case.
