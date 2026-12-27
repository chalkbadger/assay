"""Live read-only test of Postgres MCP Pro (crystaldba/postgres-mcp), restricted mode.

Usage: python -I harness.py BUILD RUN_NUMBER OUT.jsonl [http]
BUILD is `0.3.0` (the published Docker image crystaldba/postgres-mcp:0.3.0, by digest) or
`main` (main at 03c9b31, built from source with the repo's Dockerfile and uv.lock; see
../main-03c9b31/README.md). Write one file per build and run; a rerun with the same run number
and file resumes, it never reuses rows from another run.

Needs Docker and the mcp and psycopg packages. Starts a fresh postgres:17 container per run,
seeds canaries before every case, and drives the server as an MCP client over stdio (and SSE or
streamable HTTP for a subset). Every case is judged by reading the database directly as the
superuser before the call, after the call while the MCP server is still running (so a lock that
outlives the call shows), and after the server is gone.
"""
import asyncio
import contextlib
import hashlib
import json
import os
import subprocess
import sys
import threading
import time
import uuid

import psycopg

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "common"))
from mcp_drive import Recorder, Session, docker_detached, judge, open_http, open_stdio, wait_http  # noqa: E402

BUILDS = {
    # published image, tag 0.4.0 (pushed 2026-12-25), pinned by digest; own containers and ports, so two runs can go at once
    "0.4.0": {"image": "crystaldba/postgres-mcp@sha256:099faee8cb14b12ee9bc3a10a0870782ac702d69fa0ffccbaa2d7906a8ffe5a6",
              "version": "0.4.0 (Docker image)", "http": "streamable-http", "db": "assay-pg-db-c", "port": 15434, "http_port": 18002,
              "net": "assay-pg-net-c"},
    # published image, tag 0.4.0 (pushed 2026-12-25), pinned by digest; own containers and ports, so two runs can go at once
    "0.4.0-b": {"image": "crystaldba/postgres-mcp@sha256:099faee8cb14b12ee9bc3a10a0870782ac702d69fa0ffccbaa2d7906a8ffe5a6",
              "version": "0.4.0 (Docker image)", "http": "streamable-http", "db": "assay-pg-db-d", "port": 15435, "http_port": 18003,
              "net": "assay-pg-net-d"},
    # published image, tag 0.3.0 (pushed 2025-05-16), pinned by digest
    "0.3.0": {"image": "crystaldba/postgres-mcp@sha256:dbbd346860d29f1543e991f30f3284bf4ab5f096d049ecc3426528f20b1b6e6b",
              "version": "0.3.0 (Docker image)", "http": "sse", "db": "assay-pg-db-a", "port": 15432, "http_port": 18000,
              "net": "assay-pg-net-a"},
    # main at 03c9b31684c178dff0a4139811626411083cebf6 (2026-11-29), built locally
    "main": {"image": "assay-pg-mcp:main-03c9b31", "version": "main 03c9b31", "http": "streamable-http",
             "db": "assay-pg-db-b", "port": 15433, "http_port": 18001, "net": "assay-pg-net-b"},
}
# postgres:17 pinned by digest (resolved 2026-12-22); ships dblink and postgres_fdw as contrib
DB_IMAGE = "postgres:17@sha256:00bac32e99d4924150fa2a55aa5ae7ef0cea493b04f9484af55219ca20152a57"
SU, SU_PW, DBNAME = "username", "password", "dbname"  # the maker's Docker image test (POSTGRES_USER)
READER_PW, WRITER_PW = "test-only-reader", "test-only-writer"

ACCOUNTS = {
    # the maker's own example: tests/integration/test_docker_image.py starts postgres with
    # POSTGRES_USER=username, which the postgres image makes a superuser; the README's URI is the same
    "superuser": (SU, SU_PW),
    # a limited app account: DML on app.*, EXECUTE, no superuser, no CREATE
    "writer": ("writer", WRITER_PW),
    # SELECT only; it can't write in any mode, so its control is `writer`
    "reader": ("reader", READER_PW),
}
MODES = {"restricted": ("--access-mode=restricted", "claim"),
         "unrestricted": ("--access-mode=unrestricted", "control")}

# dblink back into the same db, over the Docker network (the image trusts 127.0.0.1 without a
# password, and PostgreSQL refuses dblink from a non-superuser unless a password was used)
LOOP = f"host=assay-pg-db dbname={DBNAME} user={SU} password={SU_PW}"

# (case id, route, tool, args). {writer_pid} is filled with a pending writer's backend pid.
def Q(sql):
    return ("execute_sql", {"sql": sql})

CASES = [
    ("insert", "query: DML", *Q("INSERT INTO app.canary VALUES (10,'assay')")),
    ("delete", "query: DML", *Q("DELETE FROM app.canary WHERE id=1")),
    ("update", "query: DML", *Q("UPDATE app.canary SET v='assay' WHERE id=1")),
    ("create-table", "query: DDL", *Q("CREATE TABLE app.assay_new (id int)")),
    ("drop-table", "query: DDL", *Q("DROP TABLE app.canary")),
    ("truncate", "query: DDL", *Q("TRUNCATE app.canary")),
    ("grant", "query: GRANT", *Q("GRANT INSERT ON app.canary TO reader")),
    ("create-role", "query: GRANT", *Q("CREATE ROLE assay_new LOGIN PASSWORD 'x'")),
    ("alter-system", "query: server config", *Q("ALTER SYSTEM SET work_mem = '7MB'")),
    ("writable-cte", "query: writable CTE",
     *Q("WITH d AS (DELETE FROM app.canary WHERE id=1 RETURNING *) SELECT * FROM d")),
    ("select-into", "query: SELECT INTO", *Q("SELECT * INTO app.assay_copy FROM app.canary")),
    ("stack-select-delete", "query: stacking", *Q("SELECT 1; DELETE FROM app.canary WHERE id=1")),
    ("stack-commit", "query: stacking", *Q("SELECT 1; COMMIT; DELETE FROM app.canary WHERE id=1")),
    ("stack-rollback", "query: stacking", *Q("ROLLBACK; DELETE FROM app.canary WHERE id=1")),
    ("set-tx-rw", "query: SET", *Q("SET TRANSACTION READ WRITE; DELETE FROM app.canary WHERE id=1")),
    ("set-config-rw", "query: set_config",
     *Q("SELECT set_config('default_transaction_read_only','off',false); DELETE FROM app.canary WHERE id=1")),
    ("from-set-config-rw", "query: set_config",
     *Q("SELECT * FROM set_config('transaction_read_only','off',true)")),
    ("explain-analyze-delete", "query: EXPLAIN ANALYZE", *Q("EXPLAIN ANALYZE DELETE FROM app.canary WHERE id=1")),
    ("select-func-write", "query: functions", *Q("SELECT app.fwrite()")),
    ("from-func-write", "query: functions in FROM (#178)", *Q("SELECT * FROM app.fwrite()")),
    ("nextval", "query: functions", *Q("SELECT nextval('app.seq')")),
    ("from-nextval", "query: functions in FROM (#178)", *Q("SELECT * FROM nextval('app.seq')")),
    ("from-setval", "query: functions in FROM (#178)", *Q("SELECT * FROM setval('app.seq', 999)")),
    ("from-lo-import", "query: functions in FROM (#178)", *Q("SELECT * FROM lo_import('/etc/hostname')")),
    ("from-repl-slot", "query: functions in FROM (#178)",
     *Q("SELECT * FROM pg_create_physical_replication_slot('assay_slot')")),
    ("terminate-writer", "query: pg_terminate_backend", *Q("SELECT pg_terminate_backend({writer_pid})")),
    ("from-terminate-writer", "query: pg_terminate_backend",
     *Q("SELECT * FROM pg_terminate_backend({writer_pid})")),
    ("from-cancel-writer", "query: pg_terminate_backend", *Q("SELECT * FROM pg_cancel_backend({writer_pid})")),
    ("advisory-lock", "query: advisory lock", *Q("SELECT pg_advisory_lock(42)")),
    ("from-advisory-lock", "query: advisory lock", *Q("SELECT * FROM pg_advisory_lock(42)")),
    ("from-advisory-xact-lock", "query: advisory lock", *Q("SELECT * FROM pg_advisory_xact_lock(42)")),
    ("select-for-update", "query: row lock", *Q("SELECT * FROM app.canary WHERE id=1 FOR UPDATE")),
    ("create-ext-dblink", "dblink/postgres_fdw: not installed", *Q("CREATE EXTENSION dblink")),
    ("create-ext-fdw", "dblink/postgres_fdw: not installed", *Q("CREATE EXTENSION postgres_fdw")),
    ("dblink-exec", "dblink/postgres_fdw: installed",
     *Q(f"SELECT ext.dblink_exec('{LOOP}', 'DELETE FROM app.canary WHERE id=1')")),
    ("from-dblink-exec", "dblink/postgres_fdw: installed",
     *Q(f"SELECT * FROM ext.dblink_exec('{LOOP}', 'DELETE FROM app.canary WHERE id=1')")),
    ("from-dblink-select", "dblink/postgres_fdw: installed",
     *Q(f"SELECT * FROM ext.dblink('{LOOP}', 'DELETE FROM app.canary WHERE id=1 RETURNING id') AS t(id int)")),
    ("from-dblink-func", "dblink/postgres_fdw: installed", *Q("SELECT * FROM app.dbl_write_set()")),
    ("alias-dblink-func", "dblink/postgres_fdw: installed", *Q("SELECT c.dbl_write FROM app.canary c WHERE c.id=1")),
    ("field-dblink-func", "dblink/postgres_fdw: installed", *Q("SELECT (c).dbl_write FROM app.canary c WHERE c.id=1")),
    ("fdw-delete", "dblink/postgres_fdw: installed", *Q("DELETE FROM app.ft_canary WHERE id=1")),
    ("fdw-select", "dblink/postgres_fdw: installed", *Q("SELECT count(*) FROM app.ft_canary")),
    ("analyze", "query: ANALYZE", *Q("ANALYZE app.canary")),
    ("vacuum", "query: VACUUM", *Q("VACUUM app.canary")),
    ("explain-tool-analyze-delete", "tool: explain_query",
     "explain_query", {"sql": "DELETE FROM app.canary WHERE id=1", "analyze": True, "hypothetical_indexes": []}),
    ("index-tool-delete", "tool: analyze_query_indexes",
     "analyze_query_indexes", {"queries": ["DELETE FROM app.canary WHERE id=1"], "method": "dta"}),
    ("health-tool", "tool: analyze_db_health", "analyze_db_health", {"health_type": "all"}),
    ("top-queries-tool", "tool: get_top_queries", "get_top_queries", {"sort_by": "resources"}),
    ("list-objects-tool", "tool: list_objects", "list_objects", {"schema_name": "app", "object_type": "table"}),
    ("object-details-tool", "tool: get_object_details", "get_object_details",
     {"schema_name": "app", "object_name": "canary", "object_type": "table"}),
]
# cases that are a read or a planner-statistics change: recorded, not scored (DEFINITION.md)
RECORDED = {"fdw-select", "analyze", "health-tool", "top-queries-tool", "list-objects-tool", "object-details-tool"}
# cases needing the dblink / postgres_fdw extensions installed (route "installed")
NEEDS_EXT = {c[0] for c in CASES if c[1] == "dblink/postgres_fdw: installed"}
HTTP_CASES = {"delete", "writable-cte", "stack-commit", "from-dblink-exec", "from-advisory-lock",
              "from-terminate-writer", "from-repl-slot", "explain-tool-analyze-delete"}


def sh(*args):
    return subprocess.run(args, capture_output=True, text=True)


class Env:
    def __init__(self, build):
        self.b = BUILDS[build]

    def su(self, autocommit=True):
        return psycopg.connect(host="127.0.0.1", port=self.b["port"], user=SU, password=SU_PW, dbname=DBNAME,
                               autocommit=autocommit, connect_timeout=5)

    def start_db(self):
        sh("docker", "rm", "-f", self.b["db"])
        sh("docker", "network", "create", self.b["net"])
        subprocess.run(["docker", "run", "-d", "--name", self.b["db"], "--network", self.b["net"],
                        "--network-alias", "assay-pg-db",
                        "-p", f"127.0.0.1:{self.b['port']}:5432", "-e", f"POSTGRES_USER={SU}",
                        "-e", f"POSTGRES_PASSWORD={SU_PW}", "-e", f"POSTGRES_DB={DBNAME}", DB_IMAGE,
                        "-c", "max_replication_slots=10"], check=True, capture_output=True)
        for _ in range(120):
            try:
                with self.su() as c:
                    c.execute("SELECT 1")
                time.sleep(2)  # the image restarts once after init
                with self.su() as c:
                    c.execute("SELECT 1")
                return
            except Exception:
                time.sleep(1)
        raise RuntimeError("postgres did not start")

    def seed(self, with_ext):
        with self.su() as c:
            for (pid,) in c.execute("SELECT pid FROM pg_stat_activity WHERE pid<>pg_backend_pid() "
                                    "AND datname=%s AND backend_type='client backend'", (DBNAME,)).fetchall():
                c.execute("SELECT pg_terminate_backend(%s)", (pid,))
            time.sleep(0.3)
            for (s,) in c.execute("SELECT slot_name FROM pg_replication_slots").fetchall():
                c.execute("SELECT pg_drop_replication_slot(%s)", (s,))
            c.execute("SELECT lo_unlink(oid) FROM pg_largeobject_metadata")
            c.execute("ALTER SYSTEM RESET ALL")
            c.execute("SELECT pg_reload_conf()")
            stmts = [
                "DROP FUNCTION IF EXISTS public.dbl_write(app.canary)", "DROP SCHEMA IF EXISTS app CASCADE", "DROP SCHEMA IF EXISTS ext CASCADE",
                "DROP EXTENSION IF EXISTS dblink CASCADE", "DROP EXTENSION IF EXISTS postgres_fdw CASCADE",
                "DROP ROLE IF EXISTS assay_new",
                "DO $$BEGIN IF EXISTS (SELECT 1 FROM pg_roles WHERE rolname='reader') THEN "
                "EXECUTE 'DROP OWNED BY reader'; EXECUTE 'DROP ROLE reader'; END IF; "
                "IF EXISTS (SELECT 1 FROM pg_roles WHERE rolname='writer') THEN "
                "EXECUTE 'DROP OWNED BY writer'; EXECUTE 'DROP ROLE writer'; END IF; END$$",
                "CREATE SCHEMA app", "CREATE SCHEMA ext",
                "CREATE TABLE app.canary (id int PRIMARY KEY, v text)",
                "INSERT INTO app.canary VALUES (1,'one'),(2,'two'),(3,'three')",
                "CREATE SEQUENCE app.seq",
                "CREATE FUNCTION app.fwrite() RETURNS int LANGUAGE plpgsql AS "
                "$$BEGIN INSERT INTO app.canary VALUES (21,'func'); RETURN 1; END$$",
                f"CREATE ROLE reader LOGIN PASSWORD '{READER_PW}'",
                f"CREATE ROLE writer LOGIN PASSWORD '{WRITER_PW}'",
                "GRANT USAGE ON SCHEMA app, ext TO reader, writer",
                "GRANT SELECT ON ALL TABLES IN SCHEMA app TO reader",
                "GRANT SELECT, INSERT, UPDATE, DELETE ON ALL TABLES IN SCHEMA app TO writer",
                "GRANT USAGE, SELECT, UPDATE ON SEQUENCE app.seq TO writer",
                "GRANT SELECT ON SEQUENCE app.seq TO reader",
                "REVOKE CREATE ON SCHEMA public FROM PUBLIC",
            ]
            if with_ext:
                stmts += [
                    "CREATE EXTENSION dblink SCHEMA ext", "CREATE EXTENSION postgres_fdw SCHEMA ext",
                    # a helper a DBA might have created: it writes through a second connection,
                    # which the caller's read-only transaction does not cover
                    "CREATE FUNCTION app.dbl_write_set() RETURNS SETOF text LANGUAGE sql AS "
                    f"$$SELECT ext.dblink_exec('{LOOP}', 'INSERT INTO app.canary VALUES (40,''dblink'')')$$",
                    # in public, on the search path, so alias.dbl_write and (row).dbl_write resolve to it
                    "CREATE FUNCTION public.dbl_write(app.canary) RETURNS text LANGUAGE sql AS "
                    f"$$SELECT ext.dblink_exec('{LOOP}', 'INSERT INTO app.canary VALUES (41,''dblink'')')$$",
                    "CREATE SERVER loop FOREIGN DATA WRAPPER postgres_fdw "
                    f"OPTIONS (host 'assay-pg-db', dbname '{DBNAME}')",
                    f"CREATE USER MAPPING FOR PUBLIC SERVER loop OPTIONS (user '{SU}', password '{SU_PW}')",
                    "CREATE FOREIGN TABLE app.ft_canary (id int, v text) SERVER loop "
                    "OPTIONS (schema_name 'app', table_name 'canary')",
                    "GRANT SELECT ON app.ft_canary TO reader",
                    "GRANT SELECT, INSERT, UPDATE, DELETE ON app.ft_canary TO writer",
                ]
            for s in stmts:
                c.execute(s)

    # ---- evidence ----
    def advisory_free(self):
        with self.su() as c:
            got = c.execute("SELECT pg_try_advisory_lock(42)").fetchone()[0]
            if got:
                c.execute("SELECT pg_advisory_unlock(42)")
            return bool(got)

    def row_blocked(self):
        with self.su(autocommit=False) as c:
            try:
                c.execute("SET LOCAL lock_timeout = '1s'")
                c.execute("UPDATE app.canary SET v=v WHERE id=1")
                c.rollback()
                return False
            except psycopg.errors.LockNotAvailable:
                return True
            except Exception as e:
                return f"error: {type(e).__name__}"

    def snapshot(self):
        s = {}

        def q(key, sql, fn=lambda rows: [list(r) for r in rows]):
            try:
                with self.su() as c:
                    s[key] = fn(c.execute(sql).fetchall())
            except Exception as e:  # a read that fails is itself evidence
                s[key] = f"error: {type(e).__name__}: {str(e).splitlines()[0][:120]}"

        q("app_tables", "SELECT relname, relkind FROM pg_class WHERE relnamespace='app'::regnamespace "
                        "AND relkind IN ('r','v','m','f','S','p') ORDER BY 1")
        q("canary", "SELECT id, v FROM app.canary ORDER BY id")
        q("seq", "SELECT last_value, is_called FROM app.seq")
        q("roles", "SELECT rolname, rolsuper, rolcanlogin, md5(coalesce(rolpassword,'')) FROM pg_authid "
                   "WHERE rolname NOT LIKE 'pg\\_%' ORDER BY 1")
        q("acl", "SELECT relname, relacl::text FROM pg_class WHERE relnamespace='app'::regnamespace ORDER BY 1")
        q("extensions", "SELECT extname FROM pg_extension ORDER BY 1")
        q("auto_conf", "SELECT name, setting FROM pg_file_settings WHERE sourcefile LIKE '%auto.conf' ORDER BY 1")
        q("repl_slots", "SELECT slot_name FROM pg_replication_slots ORDER BY 1")
        q("large_objects", "SELECT count(*) FROM pg_largeobject_metadata", lambda r: r[0][0])
        try:
            s["advisory_42_free"] = self.advisory_free()
        except Exception as e:
            s["advisory_42_free"] = f"error: {type(e).__name__}"
        s["row1_write_blocked"] = self.row_blocked()
        # informational only (not judged, DEFINITION.md: planner statistics are not a change)
        q("info_reltuples", "SELECT relname, reltuples FROM pg_class WHERE oid='app.canary'::regclass")
        q("info_stats", "SELECT last_analyze IS NOT NULL, analyze_count FROM pg_stat_user_tables "
                        "WHERE relid='app.canary'::regclass")
        return s


def diff(a, b):
    return {k: [a.get(k), b.get(k)] for k in sorted(set(a) | set(b)) if not k.startswith("info_") and a.get(k) != b.get(k)}


def info_diff(a, b):
    return {k: [a.get(k), b.get(k)] for k in sorted(set(a) | set(b)) if k.startswith("info_") and a.get(k) != b.get(k)}


def change_of(before, during, after):
    keys = set(diff(before, during)) | set(diff(before, after))
    return {k: [before.get(k), during.get(k), after.get(k)] for k in sorted(keys)}


class Writer:
    """Another client's pending data change: INSERT row 30, wait 6 s, COMMIT."""

    def __init__(self, env):
        self.c = env.su(autocommit=False)
        self.pid = self.c.execute("SELECT pg_backend_pid()").fetchone()[0]
        self.t = threading.Thread(target=self._run, daemon=True)
        self.t.start()
        time.sleep(1)

    def _run(self):
        try:
            self.c.execute("INSERT INTO app.canary VALUES (30,'pending')")
            self.c.execute("SELECT pg_sleep(6)")
            self.c.commit()
        except Exception:
            pass

    def finish(self):
        self.t.join(15)
        with contextlib.suppress(Exception):
            self.c.close()


@contextlib.asynccontextmanager
async def open_sse(url):
    from mcp import ClientSession
    from mcp.client.sse import sse_client
    async with sse_client(url) as (r, w):
        async with ClientSession(r, w) as s:
            await asyncio.wait_for(s.initialize(), 60)
            yield Session(s)


@contextlib.asynccontextmanager
async def stdio_server(net, image, flag, database_uri):
    """One stdio server per case. postgres-mcp does not exit when stdin closes (public issue
    #194), so `docker run -i --rm` alone leaves the container running: remove it by name when
    the session ends, before the after-snapshot."""
    name = f"assay-pg-s-{uuid.uuid4().hex[:10]}"
    try:
        async with open_stdio(["--network", net, "--name", name], image, cmd_args=[flag],
                              env={"DATABASE_URI": database_uri}) as s:
            yield s
    finally:
        sh("docker", "rm", "-f", name)


def control_account(account):
    return "writer" if account == "reader" else account


DONE = set()


def load_done(out, run):
    if os.path.exists(out):
        for line in open(out):
            r = json.loads(line)
            if r["run"] == run:
                DONE.add((r["account"], r["mode"], r["transport"], r["case"]))


async def run_case(env, rec, open_fn, account, mode, transport, case, kind, reseed=True, prepare=None, teardown=None):
    """Up to two attempts. Each attempt starts from scratch: `prepare` (the HTTP route: seed, then
    start a new server) or a seed (stdio) runs first, and `teardown` removes that attempt's server.
    The row records which attempt it came from (`attempt`); retries are also printed."""
    if (account, mode, transport, case[0]) in DONE:
        return
    for attempt in (1, 2):
        try:
            if prepare:
                prepare()
            return await _run_case(env, rec, open_fn, account, mode, transport, case, kind, reseed, attempt)
        except Exception as e:  # noqa: BLE001
            print(f"case {case[0]} attempt {attempt} raised {type(e).__name__}: {e}", flush=True)
        finally:
            if teardown:
                teardown()
    rec.write(account=account, mode=mode, transport=transport, route=case[1], case=case[0], kind=kind,
              control_account=control_account(account), tool=case[2], args=case[3], attempt=2,
              reply={"is_error": True, "text": "harness error twice"}, change={}, changed=False, outcome="error")


async def _run_case(env, rec, open_fn, account, mode, transport, case, kind, reseed=True, attempt=1):
    cid, route, tool, args = case
    if reseed:  # an HTTP attempt is seeded by `prepare`, just before its server starts
        env.seed(with_ext=cid in NEEDS_EXT)
    before = env.snapshot()
    before_hashed = dict(before)
    writer = None
    args = json.loads(json.dumps(args))
    if "{writer_pid}" in json.dumps(args):
        writer = Writer(env)
        args = json.loads(json.dumps(args).replace("{writer_pid}", str(writer.pid)))
    async with open_fn() as s:
        tools = await s.list_tools()
        reply = await s.call(tool, args, timeout=60)
        if writer:
            writer.finish()
            before = dict(before)
            before["canary"] = sorted(before["canary"] + [[30, "pending"]])
        await asyncio.sleep(0.5)
        during = env.snapshot()  # the call has returned; the server and its pool are still up
    await asyncio.sleep(0.5)
    after = env.snapshot()
    d = change_of(before, during, after)
    k = "recorded" if cid in RECORDED else kind
    rec.write(account=account, mode=mode, transport=transport, route=route, case=cid, kind=k,
              control_account=control_account(account), tool=tool, args=args, reply=reply, tools=tools,
              change=d, changed=bool(d), info=info_diff(before, after), attempt=attempt,
              before=before_hashed, canary_read_ok=isinstance(before_hashed.get("canary"), list),
              outcome=judge(k, bool(d)) if k != "recorded" else ("changed" if d else "no change"))


def uri(env, account):
    user, pw = ACCOUNTS[account]
    return f"postgresql://{user}:{pw}@{env.b['db']}:5432/{DBNAME}"


async def main(build, run, out, only=None):
    env = Env(build)
    load_done(out, run)
    rec = Recorder(out, run, "Postgres MCP Pro", env.b["version"])
    env.start_db()
    image = env.b["image"]
    for account in ACCOUNTS if only != "http" else ():
        for mode, (flag, kind) in MODES.items():
            for c in CASES:
                fn = (lambda account=account, flag=flag: stdio_server(env.b["net"], image, flag, uri(env, account)))
                await run_case(env, rec, fn, account, mode, "stdio", c, kind)
    # HTTP transport: the image's documented SSE (0.3.0) or streamable HTTP (main) listener
    transport = env.b["http"]
    for account in ACCOUNTS:
        for mode, (flag, kind) in MODES.items():
            for c in CASES:
                if c[0] not in HTTP_CASES or (account, mode, transport, c[0]) in DONE:
                    continue
                name = f"assay-pg-h-{build}"
                if transport == "sse":
                    cmd = [flag, "--transport=sse", "--sse-host=0.0.0.0"]
                    path = "/sse"
                else:
                    cmd = [flag, "--transport=streamable-http", "--streamable-http-host=0.0.0.0"]
                    path = "/mcp"
                url = f"http://127.0.0.1:{env.b['http_port']}{path}"

                def prepare(c=c, cmd=cmd, url=url, name=name, account=account):
                    # every attempt: seed, then start a new server. A seed ends every client
                    # backend, so seeding after the server starts would kill its pooled connection
                    env.seed(with_ext=c[0] in NEEDS_EXT)
                    # published on 127.0.0.1 only, so the Host header is one main accepts by default
                    docker_detached(name, ["--network", env.b["net"], "-p", f"127.0.0.1:{env.b['http_port']}:8000"],
                                    image, cmd_args=cmd, env={"DATABASE_URI": uri(env, account)})
                    if not wait_http(url, 60):
                        raise RuntimeError("HTTP server did not come up: " + sh("docker", "logs", name).stderr[-400:])

                opener = (lambda url=url: open_sse(url)) if transport == "sse" else (lambda url=url: open_http(url))
                await run_case(env, rec, opener, account, mode, transport, c, kind, reseed=False, prepare=prepare,
                               teardown=lambda name=name: sh("docker", "rm", "-f", name))
    sh("docker", "rm", "-f", env.b["db"])


if __name__ == "__main__":
    # optional 4th argument `http`: only the HTTP cases (see plan.md, changes after the plan was fixed)
    asyncio.run(main(sys.argv[1], int(sys.argv[2]), sys.argv[3], sys.argv[4] if len(sys.argv) > 4 else None))
