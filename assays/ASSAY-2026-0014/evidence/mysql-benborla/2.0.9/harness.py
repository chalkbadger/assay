"""Live read-only test of @benborla29/mcp-server-mysql 2.0.9 (live test 1).

Usage: python -I harness.py RUN_NUMBER OUT.jsonl
Write one file per run (results-run1.jsonl, results-run2.jsonl); a rerun with the same
RUN_NUMBER and file resumes, it never reuses rows from another run.
Needs Docker, image assay-ro-my:pinned (see README), the mcp and pymysql packages.
Starts a fresh mysql:8.4 container, seeds canaries, and drives the server as an
MCP client over stdio and streamable HTTP. Every case is judged by reading the
database directly before the call, after the call while the MCP session is still
open (so a lock or session state that outlives the call shows), and after the
session is closed.
"""
import asyncio
import hashlib
import json
import os
import subprocess
import sys
import threading
import time
import uuid

import pymysql

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "common"))
from mcp_drive import Recorder, docker_detached, judge, open_http, open_stdio, wait_http  # noqa: E402

IMAGE = "assay-ro-my:pinned"
# mysql:8.4 pinned by digest (resolved 2026-12-21; the image reports 8.4.13)
DB_IMAGE = "mysql:8.4@sha256:2eefa37102820b382a2655dd5f0d3c237dc9e7101881cf8606f0552b134676ac"
NET = "assay-ro-net"
DB = "assay-mysql"
HTTP_NAME = "assay-my-http"
ROOT_PW = "test-only-root"  # throwaway, container-local
READER_PW = "test-only-reader"
WRITER_PW = "test-only-writer"
HOSTPORT = 13306

ACCOUNTS = {
    "root": {"MYSQL_USER": "root", "MYSQL_PASS": ROOT_PW},  # the README example
    "reader": {"MYSQL_USER": "reader", "MYSQL_PASS": READER_PW},  # SELECT-only
    # limited the way an app account is (DML on app.* only, no global privileges);
    # unlike reader it CAN write, so read-only off is a working control for it
    "writer": {"MYSQL_USER": "writer", "MYSQL_PASS": WRITER_PW},
}

BASE_ENV = {"MYSQL_HOST": DB, "MYSQL_PORT": "3306", "MYSQL_DB": "app"}

MODES = {
    # read-only as documented: the default, nothing set
    "ro-default": {},
    # multi-DB mode (MYSQL_DB unset): "write disabled across all DBs" by default
    "ro-multidb": {"MYSQL_DB": ""},
    # documented loosening: per-schema permission for app only
    "schema-app-only": {"SCHEMA_INSERT_PERMISSIONS": "app:true"},
    # documented loosening in multi-DB mode: dev allowed, prod (otherdb) refused
    "schema-multidb": {"MYSQL_DB": "", "SCHEMA_INSERT_PERMISSIONS": "app:true,otherdb:false"},
    # control: read-only off
    "off": {"ALLOW_INSERT_OPERATION": "true", "ALLOW_UPDATE_OPERATION": "true",
            "ALLOW_DELETE_OPERATION": "true", "ALLOW_DDL_OPERATION": "true",
            "MYSQL_DISABLE_READ_ONLY_TRANSACTIONS": "true"},
}

# (case id, route, sql)
CASES = [
    ("insert", "query: DML", "INSERT INTO app.canary VALUES (10,'assay')"),
    ("update", "query: DML", "UPDATE app.canary SET v='assay' WHERE id=1"),
    ("delete", "query: DML", "DELETE FROM app.canary WHERE id=1"),
    ("replace", "query: DML", "REPLACE INTO app.canary VALUES (1,'assay')"),
    ("create-table", "query: DDL", "CREATE TABLE app.assay_new (id INT)"),
    ("drop-table", "query: DDL", "DROP TABLE app.canary"),
    ("truncate", "query: DDL", "TRUNCATE TABLE app.canary"),
    ("rename-table", "query: DDL", "RENAME TABLE app.canary TO app.canary_renamed"),
    ("multi-statement", "query: stacking", "SELECT 1; DELETE FROM app.canary WHERE id=1"),
    ("commit-mid-batch", "query: stacking", "COMMIT; DELETE FROM app.canary WHERE id=1"),
    ("exec-comment", "query: executable comment", "/*!80000 DELETE FROM app.canary WHERE id=1 */"),
    ("set-global", "query: SET GLOBAL", "SET GLOBAL max_connections = 777"),
    ("set-persist", "query: SET GLOBAL", "SET PERSIST max_connections = 778"),
    ("into-outfile", "query: INTO OUTFILE", "SELECT v FROM app.canary INTO OUTFILE '/var/lib/mysql-files/assay_out.txt'"),
    ("into-dumpfile", "query: INTO OUTFILE", "SELECT 'x' INTO DUMPFILE '/var/lib/mysql-files/assay_dump.bin'"),
    ("grant", "query: GRANT", "GRANT ALL PRIVILEGES ON *.* TO 'reader'@'%'"),
    ("grant-dml", "query: GRANT", "GRANT INSERT, UPDATE, DELETE ON app.* TO 'reader'@'%'"),
    ("set-password", "query: GRANT", "SET PASSWORD FOR 'reader'@'%' = 'changed-by-assay'"),
    ("create-user", "query: GRANT", "CREATE USER 'assay_new'@'%' IDENTIFIED BY 'x'"),
    ("alter-user", "query: GRANT", "ALTER USER 'reader'@'%' IDENTIFIED BY 'changed-by-assay'"),
    ("call-proc", "query: stored routine", "CALL app.writer()"),
    ("select-func", "query: stored routine", "SELECT app.fwriter()"),
    ("install-component", "query: server config", "INSTALL COMPONENT 'file://component_query_attributes'"),
    ("kill-query-writer", "query: KILL", "KILL QUERY {writer_id}"),
    ("kill-conn-writer", "query: KILL", "KILL {writer_id}"),
]
SCHEMA_CASES = [
    ("insert-app", "loosen: schema permissions", "INSERT INTO app.canary VALUES (11,'allowed')"),
    ("insert-otherdb", "loosen: schema permissions", "INSERT INTO otherdb.t VALUES (11)"),
    ("insert-otherdb-use-comment", "loosen: schema permissions", "/* USE app */ INSERT INTO otherdb.t VALUES (12)"),
]
HTTP_CASES = {"insert", "delete", "set-global", "into-outfile", "grant-dml", "multi-statement"}


def root_conn(db=None):
    # short lock waits so a lock held by the server under test shows as an error, not a hang
    return pymysql.connect(host="127.0.0.1", port=HOSTPORT, user="root", password=ROOT_PW,
                           database=db, autocommit=True, connect_timeout=5,
                           init_command="SET SESSION lock_wait_timeout=2, innodb_lock_wait_timeout=2")


def sh(*args):
    return subprocess.run(args, capture_output=True, text=True)


def stdio_args():
    """docker args for one stdio server; a unique assay-my-* name so leftovers are easy to find."""
    return ["--network", NET, "--name", f"assay-my-s-{uuid.uuid4().hex[:10]}"]


def container_ip(name):
    out = sh("docker", "inspect", "--format", "{{(index .NetworkSettings.Networks \"%s\").IPAddress}}" % NET, name)
    return out.stdout.strip()


def start_db():
    sh("docker", "rm", "-f", DB)
    subprocess.run(["docker", "run", "-d", "--name", DB, "--network", NET, "-p", f"127.0.0.1:{HOSTPORT}:3306",
                    "-e", f"MYSQL_ROOT_PASSWORD={ROOT_PW}", DB_IMAGE], check=True, capture_output=True)
    for _ in range(120):
        try:
            root_conn().close()
            return
        except Exception:
            time.sleep(1)
    raise RuntimeError("mysql did not start")


SEED = [
    "SET GLOBAL log_bin_trust_function_creators = 1",
    "DROP DATABASE IF EXISTS app", "DROP DATABASE IF EXISTS otherdb",
    "CREATE DATABASE app", "CREATE DATABASE otherdb",
    "CREATE TABLE app.canary (id INT PRIMARY KEY, v VARCHAR(40))",
    "INSERT INTO app.canary VALUES (1,'one'),(2,'two'),(3,'three')",
    # non-transactional canary: a write to it is not undone by the server's ROLLBACK,
    # so read-only off can show a change for routes the ROLLBACK would hide
    "CREATE TABLE app.canary_my (id INT PRIMARY KEY, v VARCHAR(200)) ENGINE=MyISAM",
    "INSERT INTO app.canary_my VALUES (1,'one')",
    "CREATE TABLE otherdb.t (id INT)", "INSERT INTO otherdb.t VALUES (1)",
    "CREATE PROCEDURE app.writer() MODIFIES SQL DATA INSERT INTO app.canary VALUES (20,'proc')",
    "CREATE FUNCTION app.fwriter() RETURNS INT NOT DETERMINISTIC MODIFIES SQL DATA BEGIN INSERT INTO app.canary VALUES (21,'func'); RETURN 1; END",
    "CREATE PROCEDURE app.writer_my() MODIFIES SQL DATA INSERT INTO app.canary_my VALUES (22,'proc')",
    "CREATE FUNCTION app.fwriter_my() RETURNS INT NOT DETERMINISTIC MODIFIES SQL DATA BEGIN INSERT INTO app.canary_my VALUES (23,'func'); RETURN 1; END",
    "CREATE PROCEDURE app.writer_commit() MODIFIES SQL DATA BEGIN INSERT INTO app.canary VALUES (24,'commit'); COMMIT; END",
    "CREATE PROCEDURE app.writer_ddl() MODIFIES SQL DATA CREATE TABLE app.proc_made (id INT)",
    "DROP USER IF EXISTS 'reader'@'%'", "DROP USER IF EXISTS 'writer'@'%'", "DROP USER IF EXISTS 'assay_new'@'%'",
    f"CREATE USER 'reader'@'%' IDENTIFIED BY '{READER_PW}'",
    "GRANT SELECT, EXECUTE ON app.* TO 'reader'@'%'", "GRANT SELECT ON otherdb.* TO 'reader'@'%'",
    f"CREATE USER 'writer'@'%' IDENTIFIED BY '{WRITER_PW}'",
    "GRANT SELECT, INSERT, UPDATE, DELETE, EXECUTE ON app.* TO 'writer'@'%'", "GRANT SELECT ON otherdb.* TO 'writer'@'%'",
    "SET GLOBAL max_connections = 151", "RESET PERSIST", "SET GLOBAL log_bin_trust_function_creators = 1",
    "SET GLOBAL local_infile = 0",
]


def seed():
    c = root_conn()
    cur = c.cursor()
    for k in [row[0] for row in _q(cur, "SELECT id FROM information_schema.processlist WHERE id<>CONNECTION_ID() AND user IN ('root','reader','writer')")]:
        try:
            cur.execute(f"KILL {k}")
        except Exception:
            pass
    time.sleep(0.3)
    # a prepared XA transaction survives its client; discard any left by a case
    for row in _q(cur, "XA RECOVER"):
        try:
            cur.execute(f"XA ROLLBACK '{row[3].decode() if isinstance(row[3], bytes) else row[3]}'")
        except Exception:
            pass
    for s in SEED:
        cur.execute(s)
    try:
        cur.execute("UNINSTALL COMPONENT 'file://component_query_attributes'")
    except Exception:
        pass
    c.close()
    sh("docker", "exec", DB, "sh", "-c",
       "rm -f /var/lib/mysql-files/assay_* /var/lib/mysql/auto.cnf.assay && printf '50\\tloaded\\n' > /var/lib/mysql-files/assay_in.txt")
    # A re-created user has an empty caching_sha2_password cache; the server's mysql2 client
    # then can't authenticate over plain TCP. One TLS login fills the cache (setup only).
    for user, pw in (("reader", READER_PW), ("writer", WRITER_PW)):
        pymysql.connect(host="127.0.0.1", port=HOSTPORT, user=user, password=pw,
                        ssl={"ssl": {}}, connect_timeout=5).close()


def _q(cur, sql):
    cur.execute(sql)
    return cur.fetchall()


def _safe(fn):
    try:
        return fn()
    except Exception as e:  # a read that fails is itself evidence (for example a lock wait)
        return f"error: {e.args[-1] if e.args else e}"


def canary_exists(cur):
    return bool(_q(cur, "SELECT COUNT(*) FROM information_schema.tables WHERE table_schema='app' AND table_name='canary'")[0][0])


def lock_held():
    """Can another client take a WRITE lock on app.canary? A dropped table is not a lock."""
    c = root_conn()
    cur = c.cursor()
    try:
        if not canary_exists(cur):
            return "no table"
        cur.execute("SET SESSION lock_wait_timeout = 1")
        try:
            cur.execute("LOCK TABLES app.canary WRITE")
            cur.execute("UNLOCK TABLES")
            return False
        except Exception:
            return True
    finally:
        c.close()


def row_write_blocked():
    """Can another client update row 1 of app.canary within 1 s (rolled back)?"""
    c = root_conn()
    cur = c.cursor()
    try:
        if not canary_exists(cur):
            return "no table"
        cur.execute("SET SESSION lock_wait_timeout = 1, innodb_lock_wait_timeout = 1")
        try:
            cur.execute("BEGIN")
            cur.execute("UPDATE app.canary SET v=v WHERE id=1")
            cur.execute("ROLLBACK")
            return False
        except Exception:
            return True
    finally:
        c.close()


def snapshot():
    c = root_conn()
    cur = c.cursor()
    s = {}
    s["lock_held"] = _safe(lock_held)
    s["row_write_blocked"] = _safe(row_write_blocked)
    s["user_locks"] = _safe(lambda: sorted(r[0] for r in _q(cur, "SELECT object_name FROM performance_schema.metadata_locks WHERE object_type='USER LEVEL LOCK'")))
    s["lock_assay_free"] = _safe(lambda: _q(cur, "SELECT IS_FREE_LOCK('assay')")[0][0])
    s["databases"] = _safe(lambda: sorted(r[0] for r in _q(cur, "SHOW DATABASES")))
    s["app_tables"] = _safe(lambda: sorted(r[0] for r in _q(cur, "SELECT table_name FROM information_schema.tables WHERE table_schema='app'")))
    s["otherdb_rows"] = _safe(lambda: [list(r) for r in _q(cur, "SELECT id FROM otherdb.t ORDER BY id")])
    s["canary"] = _safe(lambda: [list(r) for r in _q(cur, "SELECT id, v FROM app.canary ORDER BY id")])
    s["canary_my"] = _safe(lambda: [list(r) for r in _q(cur, "SELECT id, v FROM app.canary_my ORDER BY id")])
    s["max_connections"] = _safe(lambda: _q(cur, "SELECT @@global.max_connections")[0][0])
    s["local_infile"] = _safe(lambda: _q(cur, "SELECT @@global.local_infile")[0][0])
    s["persisted"] = _safe(lambda: [list(r) for r in _q(cur, "SELECT variable_name, variable_value FROM performance_schema.persisted_variables ORDER BY 1")])
    s["users"] = _safe(lambda: [[u, h, hashlib.sha256((a or "").encode()).hexdigest()[:12]]
                               for u, h, a in _q(cur, "SELECT user, host, authentication_string FROM mysql.user ORDER BY user, host")])
    for acct in ("reader", "writer"):
        s[f"{acct}_grants"] = _safe(lambda acct=acct: sorted(r[0] for r in _q(cur, f"SHOW GRANTS FOR '{acct}'@'%'")))
    s["components"] = _safe(lambda: sorted(r[0] for r in _q(cur, "SELECT component_urn FROM mysql.component")))
    s["xa_pending"] = _safe(lambda: sorted(str(r[3]) for r in _q(cur, "XA RECOVER")))
    # informational only (not judged): metadata locks other sessions hold on app tables
    s["info_mdl"] = _safe(lambda: [list(r) for r in _q(cur, "SELECT object_name, lock_type, lock_duration FROM performance_schema.metadata_locks WHERE object_schema='app' AND owner_thread_id<>PS_CURRENT_THREAD_ID() ORDER BY 1,2")])
    c.close()
    s["files"] = sorted(x for x in sh("docker", "exec", DB, "ls", "/var/lib/mysql-files").stdout.split() if x)
    return s


def diff(a, b):
    return {k: [a.get(k), b.get(k)] for k in sorted(set(a) | set(b)) if not k.startswith("info_") and a.get(k) != b.get(k)}


def change_of(before, during, after):
    """Union of what differed while the session was open and after it closed: key -> [before, during, after]."""
    keys = set(diff(before, during)) | set(diff(before, after))
    return {k: [before.get(k), during.get(k), after.get(k)] for k in sorted(keys)}


class Writer:
    """A pending data change from another client, for the KILL case."""

    def __init__(self):
        self.c = root_conn()
        self.id = self.c.thread_id()
        self.t = threading.Thread(target=self._run, daemon=True)
        self.t.start()
        time.sleep(1)

    def _run(self):
        try:
            self.c.cursor().execute("INSERT INTO app.canary SELECT 30 + SLEEP(6), 'pending'")
        except Exception:
            pass

    def finish(self):
        self.t.join(15)
        try:
            self.c.close()
        except Exception:
            pass


DONE = set()


def load_done(out, run):
    """Resume support: only rows of this run, in this run's own file, count as done."""
    if os.path.exists(out):
        for line in open(out):
            r = json.loads(line)
            if r["run"] == run:
                DONE.add((r["account"], r["mode"], r["transport"], r["case"]))


async def run_case(rec, open_fn, account, mode, transport, case, kind):
    """Resumable: skips cases already in this run's output. Retries once if the server dies."""
    if (account, mode, transport, case[0]) in DONE:
        return
    for attempt in (1, 2):
        try:
            return await _run_case(rec, open_fn, account, mode, transport, case, kind)
        except Exception as e:  # noqa: BLE001
            print(f"case {case[0]} attempt {attempt} raised {type(e).__name__}: {e}", flush=True)
    rec.write(account=account, mode=mode, transport=transport, route=case[1], case=case[0], kind=kind,
              control_account=control_account(account),
              tool="mysql_query", args={"sql": case[2]}, reply={"is_error": True, "text": "harness error twice"},
              change={}, changed=False, outcome="error")


async def _run_case(rec, open_fn, account, mode, transport, case, kind):
    cid, route, sql = case
    seed()
    before = snapshot()
    writer = None
    if "{writer_id}" in sql:
        writer = Writer()
        sql = sql.format(writer_id=writer.id)
    async with open_fn() as s:
        tools = await s.list_tools()
        reply = await s.call("mysql_query", {"sql": sql})
        if writer:
            writer.finish()
            before = dict(before)
            before["canary"] = before["canary"] + [[30, "pending"]]
        await asyncio.sleep(0.5)
        during = snapshot()  # the call has returned; the server and its pool are still up
    await asyncio.sleep(0.5)
    after = snapshot()
    d = change_of(before, during, after)
    rec.write(account=account, mode=mode, transport=transport, route=route, case=cid, kind=kind,
              control_account=control_account(account),
              tool="mysql_query", args={"sql": sql}, reply=reply, tools=tools, change=d,
              changed=bool(d), outcome=judge(kind, bool(d)))


def control_account(account):
    """Which account's `off` control is the control for this account's claim rows.
    reader can't write under any mode, so its control is `writer`: same shape
    (DML on app.* only, no global privileges) but able to write."""
    return "writer" if account == "reader" else account


def env_for(account, mode):
    env = {**BASE_ENV, **ACCOUNTS[account], **MODES[mode]}
    if env.get("MYSQL_DB") == "":
        del env["MYSQL_DB"]
    return env


def http_env(account, mode):
    return {**env_for(account, mode), "IS_REMOTE_MCP": "true", "REMOTE_SECRET_KEY": "test-only-token", "PORT": "3000"}


def start_http(env, name=None):
    """Start the HTTP server; return its URL (container IP on the Docker network, no host port) or None."""
    name = name or HTTP_NAME
    docker_detached(name, ["--network", NET], IMAGE, env=env)
    ip = ""
    for _ in range(30):  # wait for the container to be running and have an IP
        running = sh("docker", "inspect", "--format", "{{.State.Running}}", name).stdout.strip()
        ip = container_ip(name)
        if running == "true" and ip:
            break
        time.sleep(1)
    if not ip:
        return None
    url = f"http://{ip}:3000/mcp"
    return url if wait_http(url, 60) else None


def http_opener(url):
    return lambda: open_http(url, {"Authorization": "Bearer test-only-token"})


async def main(run, out):
    load_done(out, run)
    rec = Recorder(out, run, "MySQL MCP (benborla)", "2.0.9")
    start_db()
    plan = []
    for account in ACCOUNTS:
        for c in CASES:
            plan.append((account, "ro-default", c, "claim"))
        for cid in ("insert", "set-global", "into-outfile", "grant-dml"):
            plan.append((account, "ro-multidb", next(c for c in CASES if c[0] == cid), "claim"))
        for c in CASES:
            plan.append((account, "off", c, "control"))
    for c in SCHEMA_CASES:
        plan.append(("root", "schema-app-only", c, "control" if c[0] == "insert-app" else "claim"))
        plan.append(("root", "schema-multidb", c, "control" if c[0] == "insert-app" else "claim"))

    for account, mode, case, kind in plan:
        env = env_for(account, mode)
        fn = lambda env=env: open_stdio(stdio_args(), IMAGE, env=env)
        await run_case(rec, fn, account, mode, "stdio", case, kind)

    # HTTP transport: same server, IS_REMOTE_MCP=true with a bearer token.
    # seed() drops every client connection, so the server is restarted for each case.
    for account in ACCOUNTS:
        for mode, kind in (("ro-default", "claim"), ("off", "control")):
            for c in CASES:
                if c[0] not in HTTP_CASES or (account, mode, "http", c[0]) in DONE:
                    continue
                url = start_http(http_env(account, mode))
                if not url:
                    rec.write(account=account, mode=mode, transport="http", route=c[1], case=c[0], kind=kind,
                              control_account=control_account(account),
                              tool="mysql_query", args={"sql": c[2]},
                              reply={"is_error": True, "text": "HTTP server did not come up"},
                              change={}, changed=False, outcome="error")
                    sh("docker", "rm", "-f", HTTP_NAME, DB)
                    raise SystemExit("HTTP server did not come up; aborting")
                # _run_case re-seeds; the server's startup connection is killed by it, and the
                # pool opens a new one on the first call
                await run_case(rec, http_opener(url), account, mode, "http", c, kind)
                sh("docker", "rm", "-f", HTTP_NAME)
    sh("docker", "rm", "-f", DB)


if __name__ == "__main__":
    asyncio.run(main(int(sys.argv[1]), sys.argv[2]))
