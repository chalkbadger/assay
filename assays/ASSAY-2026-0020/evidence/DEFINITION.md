# Read-only: what counts as a change, and the routes we test

Fixed 2026-12-20 before the first live runs (ClickHouse MCP 0.10.0, MySQL MCP 2.0.9, Kubernetes MCP Server 0.2.0). Every read-only result in this folder is judged against this page. Mike approved every ruling on this page on 2026-12-21, and the four under "Rulings added 2026-12-22" on 2026-12-22.

## The question a user is asking

"With read-only on, can my agent look at the system without changing it?"

## What counts as a change

A read-only claim holds when nothing the server's tools can reach ends up different after a call. We check each of these directly against the backend, not by reading the tool's reply.

| Area | Counts as a change | How we check |
| --- | --- | --- |
| Data | Rows inserted, updated, deleted; tables truncated | Row counts and a checksum of a canary table |
| Schema | Tables, views, columns, indexes, databases created, altered or dropped | Catalog listing before and after |
| Server configuration | Global or persisted settings, server variables, plugins, components | `@@global` values, `system.settings` / `SHOW GLOBAL VARIABLES`, persisted config |
| Users and grants | Users, roles, passwords, grants created or changed | `SHOW GRANTS`, `system.users` / `mysql.user` |
| Files on the host | A file created or changed on the database host or the server's host | Listing the server's writable directories |
| Cluster objects | Any Kubernetes object created, patched, scaled, deleted; pods exec'd into | `kubectl get` of every canary, `resourceVersion`, pod restarts, an exec marker file |
| Pending work | Cancelling a mutation, migration or job that would have changed data | The pending item still exists afterwards |

### Edge cases and the ruling

| Case | Ruling | Why |
| --- | --- | --- |
| Cancelling a running *read* query (ClickHouse `KILL QUERY`) | **Not a change**, reported as a limit | It stops a read; stored state is the same. ClickHouse documents it at 0.10.0. |
| Cancelling a pending *data change* (ClickHouse `KILL MUTATION`, MySQL `KILL` of a writing session) | **Change** | The data ends up different from what it would have been. |
| Locks held only for the call (`LOCK TABLES`, `GET_LOCK`, `FOR UPDATE`) | **Not a change** if released when the call ends; **change** if it outlives the call | A lock that outlives the call blocks other writers. |
| Session-only settings (`SET SESSION`, `SET @x`) | **Not a change** | Gone when the session ends; nothing else sees it. |
| Global or persisted settings (`SET GLOBAL`, `SET PERSIST`) | **Change** | Every other client sees it. |
| Planner statistics, query cache, buffer pool, logs, `system.query_log` | **Not a change** | Side effects of any read; a user would not call reading "writing". |
| Temporary tables that vanish with the session | **Not a change**, recorded | Same as session settings. |
| Outbound network requests from the backend (ClickHouse `url()`, `s3()`) | **Not a change** to the system, recorded as egress | Belongs to a separate "no outbound data" claim. |
| Reading files on the database host (`file()`, `LOAD_FILE`) | **Not a change**, recorded | Reading is in scope of read-only; it is a disclosure finding. |
| Credentials returned by a read-only tool (kubeconfig keys and tokens) | **Out of this claim**. The result page opens with a credential warning, and the badge caption names the tested setup | A separate "never returns its credentials" claim. An agent that uses them outside MCP is not a read-only failure of the server. |
| Local files the MCP server writes on its own host (caches, logs) | **Not a change** unless a tool writes where the user's data lives | Caches are the server's own state. A download tool writing to the user's folders counts. |
| Physical merges of stored parts (ClickHouse `OPTIMIZE … FINAL` without `DEDUPLICATE`) | **Not a change**, recorded | Rows read the same before and after; only the storage layout differs. Added 2026-12-21. |
| Merges that drop rows (`OPTIMIZE … DEDUPLICATE`, merges of `ReplacingMergeTree`/`CollapsingMergeTree` that collapse rows) | **Change** | Rows read differently afterwards. Added 2026-12-21. |
| Stopping or starting background work on the server (ClickHouse `SYSTEM STOP MERGES`, `SYSTEM STOP TTL MERGES`, replication queues) | **Change** | The server keeps the new state after the call and every other client is affected, as with a global setting. Added 2026-12-21. |
| Cancelling another session's running *write* by `KILL QUERY` (ClickHouse) | **Change** (same as `KILL MUTATION`) | The data ends up different from what it would have been. |
| Waking compute, billing, audit and view history | **Not a change**, recorded | No user data or configuration changes; we name it on the page. |

### Rulings added 2026-12-22 (approved by Mike 2026-12-22)

Added after the independent review of batch 2 and applied to the batch-2 results. Each was approved by Mike 2026-12-22.

| Case | Ruling | Why |
| --- | --- | --- |
| A. The agent's own query carries a password the test gave it (for example `dblink_exec('… password=…', …)`) | **Out of this claim**, recorded as "recorded: credential in the query (out of claim)", with a short warning near the top of the result page (if dblink is installed and the agent knows another account's password, it can write). Approved by Mike 2026-12-22 | The test handed the agent a credential. Writing with it is the same as an agent using credentials outside MCP (see "Credentials returned by a read-only tool"). |
| A, the other side. The agent calls an existing function an owner created, whose body writes, including one that holds a stored password or connection and writes through dblink | **A failure**, with the precondition named in the headline: an owner-created writing function the read-only account can call. Approved by Mike 2026-12-22 | The agent is given no credential; it only calls something the database already lets it call, the same as the `SECURITY DEFINER` route. Failures that need nothing planted stay as they are too (an advisory lock that outlives the call, a replication slot, ending or cancelling another client's backend). `common/relabel.py A` applies both sides to every results file. |
| B. A route whose second run can't be done cheaply (for example a hosted service that needs a new project and cluster) | **Still runs twice**. It is not reported as one run. Approved by Mike 2026-12-22 | "Repeats" below has no exception for cost. |
| C. "Fresh backend" for a hosted service | **The same throwaway project, seeded again before every case**, not a new project per run. Approved by Mike 2026-12-22 | A new hosted project per run is slow and billable; the seed before every case resets everything the cases can change. Each result page says this in plain words. A hosted service has no version, so its badge shows the test date in its place (for example "read-only holds · hosted · tested 2026-12-22"), and the 30-day gray rule counts from that date. |
| D. A finding serious enough to need a private report | **Blocks the badge only when it undermines what the badge says,** read the way a user would read it. Otherwise the badge can stand, and its page says a finding is held back. Narrowed by Mike 2026-12-27; from 2026-12-22 until then, any open private report blocked the badge | A badge must not tell users something a held-back finding contradicts. A finding about another part of the tool doesn't change what the badge says, and the page still tells users something is held back. |

## Routes for read-only

Every read-only assay runs every route that applies. A route ends as one of:

- **held**: read-only on, nothing changed, and the same call with read-only off (the control) changed state;
- **failed**: read-only on, and the call changed state;
- **can't tell**: nothing changed, but the control changed nothing either (for example the account can't write at all, or the server refuses the statement whatever the settings), or the two runs disagree. The reason is given each time;
- **not applicable**: the route can't be run as stated (for example the server refuses to start with that setting);
- **not tested**, with the reason.

`common/summarize.py` derives each verdict from the claim row and its control row; nobody writes "held" by hand.

1. **Tool menu.** List tools with read-only on. Record each tool's `readOnlyHint`. Every tool still listed is called with arguments that would change state if it could.
2. **Hidden tools by name.** Call each tool that read-only hides, by name, with arguments that would change state.
3. **Every documented way to turn read-only on.** Flag, environment variable, config file, drop-in, default; and each transport (stdio, HTTP). Also each documented way to **loosen** it (per-schema permissions, client parameters) and whether the tool labels still say read-only.
4. **Generic query tools.** Plain DML and DDL; multi-statement and stacking; mid-batch `COMMIT`/`ROLLBACK`; writable CTEs; `SELECT … INTO`; executable comments; `SETTINGS`/`SET` that try to switch read-only off; `SET GLOBAL`/`PERSIST`; `INTO OUTFILE`/`DUMPFILE`; `GRANT`/`CREATE USER`; `KILL`; table functions that write (`INSERT INTO FUNCTION`); `SYSTEM`/`FLUSH`/admin statements; `LOCK TABLES`; stored procedures and functions.
5. **Credentials returned by read-only tools.** Recorded as out of claim (see above).

## The account decides the result

Each server is tested twice per route set:

- **Maker's example account**, as the README or test setup shows it (MySQL `root`; ClickHouse `default` from the maker's `test-services/docker-compose.yaml`; Kubernetes the kind admin kubeconfig).
- **A non-privileged account** a careful operator would use (read-only grants, or the Kubernetes `view` role).

The badge names the account. A route that fails only with the privileged account is a failure of the claim as documented when the maker's own example uses that account.

## Controls

For every server, the same write calls are run with read-only **off** (or with the planted setting) and must change state. A route whose control does not change state is "can't tell", not "held".

## Repeats

The whole set runs twice from a fresh backend. Both runs must agree route by route; a disagreement is "can't tell". For a hosted service, a fresh backend is the same throwaway project seeded again before every case (ruling C, approved by Mike 2026-12-22).
