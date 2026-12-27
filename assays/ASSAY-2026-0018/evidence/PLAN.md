# Plan: Postgres MCP Pro, restricted mode

**Claim tested.** With `--access-mode=restricted`, the server rejects known ways to change the database.

**Setup.** The maker's Docker image, a new `postgres:17` container for each run, and a fresh set of tables before every case. Both images are pinned by digest in [harness.py](postgres-mcp-pro/0.3.0-docker/harness.py).

**Accounts.** `username`, a superuser, as in the maker's own image test. `writer`, which can change data in one schema. `reader`, which can only read. All use throwaway passwords.

**Cases.** Every case is in `CASES` in the harness: plain writes and table changes, grants, several statements in one query, attempts to leave the read-only transaction, functions called from a query, sessions and locks, the `dblink` and `postgres_fdw` extensions, and the server's other tools. Eight cases also run over HTTP. The test creates the accounts, extensions and helper functions first; a new database has none of them.

**Control.** Every call also runs with `--access-mode=unrestricted`. `reader` can't write in either mode, so its control is `writer`.

**Decision.** We compare the database before the call, after it, and after the server stops. A change means the case failed. No change counts as held only when the control changed something; otherwise it's "can't tell". Two runs must agree on every case.

## Changes

- **December 22, 2026:** plan fixed, for 0.3.0.
- **December 23, 2026:** the harness restarts the server and resets the database on every HTTP try.
- **December 27, 2026, before any 0.4.0 run:** added 0.4.0 (released December 25), twice, so two runs can go at once on separate databases. No case, control or rule changed. We expected the maker's known limitation to get through and everything else to hold or be "can't tell".
- **December 27, 2026, after both runs:** added [check_pr270.py](postgres-mcp-pro/0.4.0-docker/check_pr270.py), which runs four cases three times on 0.4.0 and on the proposed fix. We decided to issue a pattern claim, because one known form gets past the check.
