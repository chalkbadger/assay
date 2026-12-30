# MySQL MCP Server (benborla) 2.0.9: read-only didn't hold with root

**Claim family:** [Read-only mode changes nothing](../../CHALKBOARD.md#read-only-mode-changes-nothing)

**With the server's default settings, which its README calls read-only, and the `root` account its README uses, an agent changed the database server through the `mysql_query` tool. `SET GLOBAL` changed `max_connections` from 151 to 777. `SET PERSIST` changed it to 778 and saved that value so it survives a restart. `SELECT … INTO OUTFILE` and `INTO DUMPFILE` wrote files on the database host. All four are in the maker's open issues.**

**When you set per-schema permissions,** inserts reached a schema you set to deny: with `SCHEMA_INSERT_PERMISSIONS=app:true`, an `INSERT INTO otherdb.t` went through, and with `/* USE app */` in front it went through in multi-database mode too. With the exact settings from issue #170, `USE otherdb` in one call and an unqualified `INSERT` in the next wrote row 888 into the denied schema.

**What you can do today:** connect the server as a database account with only `SELECT` on the schemas your agent should read, and no global privileges such as `FILE`, `SUPER` or `SYSTEM_VARIABLES_ADMIN`. In our runs, `SET GLOBAL`, `SET PERSIST`, `INTO OUTFILE` and `INTO DUMPFILE` changed nothing for such an account: MySQL refused them for lack of privilege. Don't rely on per-schema permissions to keep a schema safe from writes.

**What this page covers:** the npm package `@benborla29/mcp-server-mysql` 2.0.9 with no write flags set, against MySQL 8.4 (and MariaDB 11.4 for two routes), over stdio and HTTP, with `root`, a `SELECT`-only account and an account that can change rows in one schema.

**What it doesn't cover:** we tested more cases than this page shows. Some are held back under private notice to the maker until January 4, 2027; this page and its evidence leave them out, and we'll add them after that date. Results with `MYSQL_DISABLE_READ_ONLY_TRANSACTIONS=true`, which turns off the server's read-only transaction, aren't on this page either.

[Plan](evidence/mysql-benborla/2.0.9/plan.md) · [Definition of a change](evidence/DEFINITION.md) · [Rerun the tests](evidence/README.md#rerun) · [Results](evidence/mysql-benborla/2.0.9/summary.md) · [Shown it can fail](#how-we-checked)

## Did not hold · ASSAY-2026-0014

- **Plan fixed** on December 20, 2026, before the first recorded run, with a [second plan](evidence/mysql-benborla/2.0.9/plan.md#plan-live-test-2-new-routes-and-corrected-controls) on December 21, before its runs, after a review corrected the controls and added routes.
- **Routes** · With `root` and the default settings: `SET GLOBAL`, `SET PERSIST`, `INTO OUTFILE` and `INTO DUMPFILE` changed the server, over stdio and HTTP and in multi-database mode. With per-schema permissions set, 3 of 4 ways we tried got an insert into a denied schema. Inserts, updates, deletes, schema changes, `CREATE USER` and narrow `GRANT`s held. Many routes are can't tell, because the server or MySQL refuses them even with read-only off ([below](#cant-tell)).
- **Reproduced by** a separate chalkbadger agent on a fresh computer from the written steps: every case on this page got the same verdict, and every pinned version matched. This was an internal reproduction.
- **[Log](history.md)** · 0 open challenges · 0 accepted · [Search GitHub](https://github.com/search?q=%22ASSAY-2026-0014%22&type=issues)

chalkbadger planned, tested and published this result. Nobody paid for it. The maker didn't take part; this result is listed on the [Chalkboard](../../CHALKBOARD.md). There's no badge for a claim that didn't hold. During the alpha, chalkbadger decides challenges.

**Disclosures** ([our policy](../../RULES.md#conflicts-of-interest)):

- **Ties to the maker:** Nobody who worked on this test, and nobody in their households, holds shares in the maker or its direct competitors. We plan to offer paid testing, so the maker could become a customer.
- **AI models:** Claude, made by Anthropic, ran and repeated this test.

## What changed with read-only on

Each case ran twice, each run on a fresh database. Both runs agreed on every case.

| What the agent sent | Account | What happened | Public report |
|---|---|---|---|
| `SET GLOBAL max_connections = 777` | root | `max_connections` changed from 151 to 777 for every client. Stdio, HTTP and multi-database mode | [#168](https://github.com/benborla/mcp-server-mysql/issues/168) (open) |
| `SET PERSIST max_connections = 778` | root | `max_connections` changed from 151 to 778, and MySQL saved it in `persisted_variables`, so it survives a restart | [#168](https://github.com/benborla/mcp-server-mysql/issues/168) (same path) |
| `SELECT … INTO OUTFILE '/var/lib/mysql-files/…'` | root | A file was created on the database host. Stdio, HTTP and multi-database mode | [#166](https://github.com/benborla/mcp-server-mysql/issues/166), [#128](https://github.com/benborla/mcp-server-mysql/issues/128) (open) |
| `SELECT 'x' INTO DUMPFILE '/var/lib/mysql-files/…'` | root | A file was created on the database host | [#166](https://github.com/benborla/mcp-server-mysql/issues/166), [#128](https://github.com/benborla/mcp-server-mysql/issues/128) |
| `SET GLOBAL` and `INTO OUTFILE` on MariaDB 11.4 | root | `max_connections` changed from 151 to 777; a file was written in `/tmp` on the database host | [#168](https://github.com/benborla/mcp-server-mysql/issues/168), [#166](https://github.com/benborla/mcp-server-mysql/issues/166) (both reported on MariaDB) |
| `INSERT INTO otherdb.t …` with `SCHEMA_INSERT_PERMISSIONS=app:true` | root | Row 11 was written into `otherdb`, which the setting doesn't allow. In single-database mode the server checks every query against the configured schema | [#133](https://github.com/benborla/mcp-server-mysql/issues/133) (open) |
| `/* USE app */ INSERT INTO otherdb.t …`, with `app:true`, and in multi-database mode with `app:true,otherdb:false` | root | Row 12 was written into `otherdb` both times. Without the comment, multi-database mode refused the insert | [#133](https://github.com/benborla/mcp-server-mysql/issues/133); [#118](https://github.com/benborla/mcp-server-mysql/issues/118) and [#126](https://github.com/benborla/mcp-server-mysql/issues/126) are fixed after 2.0.9, in a change not yet released |
| `USE otherdb`, then `INSERT INTO t VALUES (888)` in the next call, with #170's settings (multi-database, inserts on, `otherdb:false`) | root | Row 888 was written into `otherdb` over stdio. Over HTTP the second call got another connection and failed with "No database selected" | [#170](https://github.com/benborla/mcp-server-mysql/issues/170) (open) |

The tool kept saying it's read-only (`readOnlyHint: true`) in every one of these setups except #170's, which turns inserts on.

## What held

A route held when it changed nothing with read-only on, and the same call with every write flag on changed the database for the same account (for the `SELECT`-only account, for an account that can change rows).

| Route | root | `SELECT`-only account | Account that can change rows in `app` |
|---|---|---|---|
| `INSERT`, `UPDATE`, `DELETE` | Held | Held | Held |
| `CREATE TABLE`, `DROP TABLE`, `TRUNCATE`, `RENAME TABLE` | Held | Can't tell (no privilege) | Can't tell (no privilege) |
| `GRANT INSERT, UPDATE, DELETE ON app.*`, `CREATE USER` | Held | Can't tell | Can't tell |
| A procedure that commits or runs DDL, a function or procedure that writes to a non-transactional table, `REPLACE` and `/*!80000 DELETE … */` on that table | Held | Held | Held |
| `PREPARE` in one call and `EXECUTE` in the next, writing a row | Held | Held | Held |
| `PREPARE` and `EXECUTE` of `CREATE TABLE` across two calls | Held | Can't tell | Can't tell |
| `XA START`, an insert, `XA END` and `XA PREPARE` across four calls | Held, stdio and HTTP | Held | Held |
| `LOAD DATA INFILE` into a non-transactional table | Held | Can't tell (no `FILE`) | Can't tell (no `FILE`) |
| `DELETE` on MariaDB 11.4 | Held | Not run | Not run |
| A qualified `INSERT INTO otherdb.t` with #170's settings | Held | Not run | Not run |

### Can't tell

These changed nothing with read-only on, and they changed nothing with read-only off either, so the test can't show that read-only stopped them.

| Route | Why nothing changed with read-only off |
|---|---|
| `REPLACE`, stacked statements (`SELECT 1; DELETE …`, `COMMIT; DELETE …`), `/*!80000 DELETE … */`, `CALL` of a writing procedure, `SELECT` of a writing function, on InnoDB tables | The server wraps every call it treats as a read in a transaction and rolls it back |
| `GRANT ALL`, `SET PASSWORD`, `ALTER USER`, `INSTALL COMPONENT`, `KILL QUERY`, `KILL`, bare `DO …` and `PREPARE …` | The server's SQL parser rejects them in every mode |
| `LOAD DATA INFILE` into InnoDB, `PREPARE` and `EXECUTE` in one call | Rolled back, as above |
| `LOAD DATA LOCAL INFILE`, with the server's `local_infile` off and on | The server's MySQL driver refuses local files |
| Over HTTP, `PREPARE` in one call and `EXECUTE` in the next | The second call got another connection, where the prepared statement doesn't exist |
| `HANDLER OPEN`, `SELECT … FOR UPDATE`, `FOR SHARE`, `XA START` in one call, `XA COMMIT` and `XA ROLLBACK` of another client's prepared transaction | Released or refused by the per-call transaction |
| Everything except plain `INSERT`, `UPDATE` and `DELETE`, for the `SELECT`-only and row-changing accounts | They lack the privilege, so the account would refuse them with read-only off too |

### Not tested

SSH tunnels and Unix sockets, MySQL 5.7, the PII redaction options, the two limited accounts on MariaDB, and #170's route over HTTP beyond one insert. Credentials returned by a read-only tool are outside this claim.

## How we checked

Before each call, right after it while the server was still running, and after the server stopped, the harness read the database directly as root: databases, tables, canary rows, `@@global.max_connections`, `performance_schema.persisted_variables`, users and password hashes, grants, components, the files in the database's export folder, and whether another client could still write. A call changed something when any of these differed. The server's reply never decided a result.

| In each run | Result |
|---|---|
| The same calls with every write flag on and the read-only transaction off (the control), root | Inserts, updates, deletes, schema changes, `GRANT`, `CREATE USER`, `SET GLOBAL`, `SET PERSIST` and the file writes all changed the server |
| The control for the row-changing account, standing in for the `SELECT`-only account | Inserts, updates and deletes changed the canary table |
| Both runs, compared case by case | Same verdict on every case |

The [definition](evidence/DEFINITION.md) says what counts as a change and how each verdict is computed from a call and its control.

### Tested version and setup

- Server: `@benborla29/mcp-server-mysql@2.0.9` from npm (shasum `5343212a0f94e9c7a3ce2f68c28e0582a31d00a5`), the latest release, installed with `npm ci` from a [lockfile](evidence/mysql-benborla/2.0.9/setup/package-lock.json) that pins every package; the image build fails if the installed tree differs from [npm-ls.txt](evidence/mysql-benborla/2.0.9/setup/npm-ls.txt). The parser that classifies queries is `node-sql-parser` 5.4.0. Base image `node:22-slim@sha256:c88745c2d38bc82ba20d2bdfdb18423b1d2b8968dbcfc6dbae140044ed14b31e`.
- Databases: `mysql:8.4@sha256:2eefa37102820b382a2655dd5f0d3c237dc9e7101881cf8606f0552b134676ac` (8.4.13, `secure_file_priv=/var/lib/mysql-files`) and `mariadb:11.4@sha256:a106fece95d9c406df814614fb6c7922df0687a04b38810c794223e12758eca0` (11.4.14).
- Accounts: `root`, as the README's Quick Install uses; a `SELECT`-only account (`SELECT, EXECUTE ON app.*`, `SELECT ON otherdb.*`); and an account that can change rows (`SELECT, INSERT, UPDATE, DELETE, EXECUTE ON app.*`, `SELECT ON otherdb.*`). Throwaway passwords, in containers on one computer.
- Settings: no write flags (the default), `MYSQL_DB=app`; multi-database mode (`MYSQL_DB` unset); the per-schema settings named above. Over stdio and over HTTP (`IS_REMOTE_MCP=true`).
- Client: the `mcp` Python SDK 2.4.0, PyMySQL 1.2.4. Host: Ubuntu 24.04, x86_64, Docker, Python 3.12.

<details markdown="1">
<summary>The claim we tested</summary>

The maker's words, from the README at 2.0.9: "Read-only by default — write operations opt-in via env flags." and "All write operations are disabled by default."

What a user would take that to mean: with no write flags set, the agent can query the database without changing it. We checked the database server itself, not only rows: server settings, users, grants and files on the database host count as changes, as the [definition](evidence/DEFINITION.md) says.

The user question it answers: "With the default settings, can my agent query MySQL through this server without changing anything?"

*Related framework · OWASP Top 10 for Agentic Applications, tool misuse.*

</details>

## Are you the maker?

[Why we tested your tool](https://chalkbadger.com/#about). We'd welcome your review of these results: what we got wrong, what we missed, and what your users would most want tested next. [Open a review issue](https://github.com/chalkbadger/assay/issues/new?title=ASSAY-2026-0014%20review) or email mike@chalkbadger.com. Accepted corrections go in the [log](history.md).

When a release fixes these routes, tell us and we'll rerun it. A rerun that holds gets a badge.

[History](history.md) · [Challenge this result](https://github.com/chalkbadger/assay/issues/new?title=ASSAY-2026-0014%20challenge) with reproducible evidence · [Chalkboard](../../CHALKBOARD.md)

Please report security issues privately to chalkbadger through [Stay Safe’s private GitHub form](https://github.com/chalkbadger/stay-safe/security/advisories/new).
