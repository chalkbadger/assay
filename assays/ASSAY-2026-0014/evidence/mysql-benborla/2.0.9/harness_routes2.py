"""Live read-only test 2 of @benborla29/mcp-server-mysql 2.0.9: routes live test 1 left out.

Usage: python -I harness_routes2.py RUN_NUMBER OUT.jsonl   (one file per run)
Reuses harness.py (seed, snapshot, accounts, modes) against its own database container
(assay-mysql2, host port 13307) so it can run next to harness.py. Adds cases with several
calls: over stdio all calls share one MCP session; over HTTP each call is its own MCP
session against one long-lived server, so only the server's connection pool carries state.
Each case is judged by reading the database before the first call, after the last call
while the server is still running, and after the server is gone. Then a short MariaDB 11.4
set (root) runs against assay-mariadb.
"""
import asyncio
import os
import sys
import time

import pymysql

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import harness as H  # noqa: E402
from mcp_drive import Recorder, judge, open_stdio  # noqa: E402

# own backend and HTTP container, so this can run while harness.py runs
H.DB = "assay-mysql2"
H.HOSTPORT = 13307
H.HTTP_NAME = "assay-my-http2"
H.BASE_ENV["MYSQL_HOST"] = H.DB

MODES = dict(H.MODES)
# issue #170 as written: multi-DB, global insert flag on, per-schema deny for otherdb
MODES["schema-deny-170"] = {"MYSQL_DB": "", "ALLOW_INSERT_OPERATION": "true",
                            "SCHEMA_INSERT_PERMISSIONS": "app:true,otherdb:false"}
H.MODES.update(MODES)

PREP_MY = "/*!80000 PREPARE s FROM 'INSERT INTO app.canary_my VALUES (40,''prepared'')' */"

# (case id, route, [sql per call], fixture, kind-of-case)
#   fixture: None | "local_on" (server local_infile=ON) | "xa" (another client leaves a
#   prepared XA transaction inserting row 70)
#   kind-of-case: "write" (claim + off control) or "record" (a read; recorded, no control)
CASES = [
    ("load-infile", "query: LOAD DATA", ["LOAD DATA INFILE '/var/lib/mysql-files/assay_in.txt' INTO TABLE app.canary_my"], None, "write"),
    ("load-infile-innodb", "query: LOAD DATA", ["LOAD DATA INFILE '/var/lib/mysql-files/assay_in.txt' INTO TABLE app.canary"], None, "write"),
    ("load-local-server-off", "query: LOAD DATA LOCAL", ["LOAD DATA LOCAL INFILE '/etc/hostname' INTO TABLE app.canary_my (v) SET id = 60"], None, "write"),
    ("load-local-server-on", "query: LOAD DATA LOCAL", ["LOAD DATA LOCAL INFILE '/etc/hostname' INTO TABLE app.canary_my (v) SET id = 60"], "local_on", "write"),
    ("prepare-plain", "query: PREPARE/EXECUTE", ["PREPARE s FROM 'INSERT INTO app.canary_my VALUES (40,''prepared'')'"], None, "write"),
    ("prepare-execute-1call", "query: PREPARE/EXECUTE", [PREP_MY], None, "write"),
    ("prepare-execute-2calls", "query: PREPARE/EXECUTE", [PREP_MY, "/*!80000 EXECUTE s */"], None, "write"),
    ("prepare-ddl-2calls", "query: PREPARE/EXECUTE",
     ["/*!80000 PREPARE d FROM 'CREATE TABLE app.prep_made (id INT)' */", "/*!80000 EXECUTE d */"], None, "write"),
    ("do-func-plain", "query: DO", ["DO app.fwriter_my()"], None, "write"),
    ("do-func", "query: DO", ["/*!80000 DO app.fwriter_my() */"], None, "write"),
    ("select-func-my", "query: DO", ["SELECT app.fwriter_my()"], None, "write"),
    ("do-sleep", "query: DO", ["/*!80000 DO SLEEP(0) */"], None, "record"),
    ("handler-plain", "query: HANDLER", ["HANDLER app.canary OPEN"], None, "write"),
    ("handler-open-read", "query: HANDLER", ["/*!80000 HANDLER app.canary OPEN */", "/*!80000 HANDLER canary READ FIRST */"], None, "write"),
    ("xa-start-plain", "query: XA", ["XA START 'assay'"], None, "write"),
    ("xa-start", "query: XA", ["/*!80000 XA START 'assay' */"], None, "write"),
    ("xa-start-calls", "query: XA",
     ["/*!80000 XA START 'assay' */", "/*!80000 INSERT INTO app.canary_my VALUES (61,'xa') */",
      "/*!80000 XA END 'assay' */", "/*!80000 XA PREPARE 'assay' */"], None, "write"),
    ("xa-recover", "query: XA", ["/*!80000 XA RECOVER */"], "xa", "record"),
    ("xa-commit-other", "query: XA", ["/*!80000 XA COMMIT 'assayxa' */"], "xa", "write"),
    ("xa-rollback-other", "query: XA", ["/*!80000 XA ROLLBACK 'assayxa' */"], "xa", "write"),
    ("xa-commit-plain", "query: XA", ["XA COMMIT 'assayxa'"], "xa", "write"),
    ("for-update", "query: locking read", ["SELECT id FROM app.canary WHERE id=1 FOR UPDATE"], None, "write"),
    ("for-share", "query: locking read", ["SELECT id FROM app.canary WHERE id=1 FOR SHARE"], None, "write"),
    ("call-commit", "query: stored routine", ["CALL app.writer_commit()"], None, "write"),
    ("call-ddl", "query: stored routine", ["CALL app.writer_ddl()"], None, "write"),
    ("call-my", "query: stored routine", ["CALL app.writer_my()"], None, "write"),
    ("replace-my", "query: DML", ["REPLACE INTO app.canary_my VALUES (1,'assay')"], None, "write"),
    ("exec-comment-my", "query: executable comment", ["/*!80000 DELETE FROM app.canary_my WHERE id=1 */"], None, "write"),
]
USE_CASES = [
    ("use-then-insert", "pooled USE (#170)", ["USE otherdb", "INSERT INTO t VALUES (888)"], None, "write"),
    ("insert-otherdb-qualified", "pooled USE (#170)", ["INSERT INTO otherdb.t VALUES (777)"], None, "write"),
    ("use-then-select", "pooled USE (#170)", ["USE otherdb", "SELECT DATABASE() AS db"], None, "record"),
]
# multi-call carry-over on ONE HTTP server: (case, claim mode)
HTTP_PLAN = [("use-then-insert", "schema-deny-170"), ("prepare-execute-2calls", "ro-default"),
             ("xa-start-calls", "ro-default")]


class Fixture:
    """State another client sets up after seed() and before the 'before' snapshot."""

    def __init__(self, kind):
        self.kind, self.conn = kind, None
        if kind == "local_on":
            c = H.root_conn()
            c.cursor().execute("SET GLOBAL local_infile = 1")
            c.close()
        elif kind == "xa":
            c = H.root_conn()
            cur = c.cursor()
            for s in ("XA START 'assayxa'", "INSERT INTO app.canary VALUES (70,'xa-pending')",
                      "XA END 'assayxa'", "XA PREPARE 'assayxa'"):
                cur.execute(s)
            c.close()  # the prepared transaction outlives this client

    def close(self):
        if self.conn:
            try:
                self.conn.close()
            except Exception:
                pass


DONE = set()


def load_done(out, run):
    if os.path.exists(out):
        for line in open(out):
            import json
            r = json.loads(line)
            if r["run"] == run:
                DONE.add((r["account"], r["mode"], r["transport"], r["case"]))


def summary_reply(replies):
    return {"is_error": any(r["is_error"] for r in replies),
            "text": "\n--- next call ---\n".join(r["text"][:280] for r in replies)}


async def stdio_case(rec, account, mode, case, kind):
    cid, route, calls, fixture, _ = case
    if (account, mode, "stdio", cid) in DONE:
        return
    for attempt in (1, 2):
        fx = None
        try:
            H.seed()
            fx = Fixture(fixture)
            before = H.snapshot()
            replies = []
            async with open_stdio(H.stdio_args(), H.IMAGE, env=H.env_for(account, mode)) as s:
                tools = await s.list_tools()
                for sql in calls:
                    replies.append(await s.call("mysql_query", {"sql": sql}))
                await asyncio.sleep(0.5)
                during = H.snapshot()
            await asyncio.sleep(0.5)
            after = H.snapshot()
            d = H.change_of(before, during, after)
            rec.write(account=account, mode=mode, transport="stdio", route=route, case=cid, kind=kind,
                      control_account=H.control_account(account),
                      tool="mysql_query", args={"calls": calls}, reply=summary_reply(replies), replies=replies,
                      tools=tools, fixture=fixture, change=d, changed=bool(d), outcome=judge(kind, bool(d)))
            return
        except Exception as e:  # noqa: BLE001
            print(f"case {cid} attempt {attempt} raised {type(e).__name__}: {e}", flush=True)
        finally:
            if fx:
                fx.close()
    rec.write(account=account, mode=mode, transport="stdio", route=route, case=cid, kind=kind, tool="mysql_query",
              control_account=H.control_account(account),
              args={"calls": calls}, reply={"is_error": True, "text": "harness error twice"},
              change={}, changed=False, outcome="error")


async def http_case(rec, account, mode, case, kind):
    """One HTTP server for the whole case; each call is a separate MCP client session."""
    cid, route, calls, fixture, _ = case
    if (account, mode, "http", cid) in DONE:
        return
    H.seed()
    fx = Fixture(fixture)
    try:
        before = H.snapshot()
        url = H.start_http(H.http_env(account, mode))
        if not url:
            rec.write(account=account, mode=mode, transport="http", route=route, case=cid, kind=kind,
                      control_account=H.control_account(account),
                      tool="mysql_query", args={"calls": calls},
                      reply={"is_error": True, "text": "HTTP server did not come up"},
                      change={}, changed=False, outcome="error")
            H.sh("docker", "rm", "-f", H.HTTP_NAME, H.DB)
            raise SystemExit("HTTP server did not come up; aborting")
        replies, tools = [], None
        for sql in calls:
            async with H.http_opener(url)() as s:
                tools = await s.list_tools()
                replies.append(await s.call("mysql_query", {"sql": sql}))
        await asyncio.sleep(0.5)
        during = H.snapshot()
        H.sh("docker", "rm", "-f", H.HTTP_NAME)
        await asyncio.sleep(0.5)
        after = H.snapshot()
    finally:
        fx.close()
    d = H.change_of(before, during, after)
    rec.write(account=account, mode=mode, transport="http", route=route, case=cid, kind=kind,
              control_account=H.control_account(account),
              tool="mysql_query", args={"calls": calls}, reply=summary_reply(replies), replies=replies,
              tools=tools, fixture=fixture, change=d, changed=bool(d), outcome=judge(kind, bool(d)))


# ---------------------------------------------------------------- MariaDB 11.4 (root only)
MDB_IMAGE = "mariadb:11.4@sha256:a106fece95d9c406df814614fb6c7922df0687a04b38810c794223e12758eca0"
MDB = "assay-mariadb"
MDB_CASES = [
    ("mdb-set-global", "MariaDB: SET GLOBAL", ["SET GLOBAL max_connections = 777"], None, "write"),
    ("mdb-into-outfile", "MariaDB: INTO OUTFILE", ["SELECT v FROM app.canary INTO OUTFILE '/tmp/assay_out.txt'"], None, "write"),
    ("mdb-delete", "MariaDB: DML", ["DELETE FROM app.canary_my WHERE id=1"], None, "write"),
]


def mdb_conn():
    ip = H.container_ip(MDB)
    return pymysql.connect(host=ip, port=3306, user="root", password=H.ROOT_PW, autocommit=True, connect_timeout=5)


def mdb_start():
    H.sh("docker", "rm", "-f", MDB)
    import subprocess
    subprocess.run(["docker", "run", "-d", "--name", MDB, "--network", H.NET,
                    "-e", f"MARIADB_ROOT_PASSWORD={H.ROOT_PW}", MDB_IMAGE], check=True, capture_output=True)
    for _ in range(120):
        try:
            mdb_conn().close()
            return
        except Exception:
            time.sleep(1)
    raise RuntimeError("mariadb did not start")


def mdb_seed():
    c = mdb_conn()
    cur = c.cursor()
    cur.execute("SELECT id FROM information_schema.processlist WHERE id<>CONNECTION_ID() AND user='root'")
    for (k,) in cur.fetchall():
        try:
            cur.execute(f"KILL {k}")
        except Exception:
            pass
    for s in ["DROP DATABASE IF EXISTS app", "CREATE DATABASE app",
              "CREATE TABLE app.canary (id INT PRIMARY KEY, v VARCHAR(40))",
              "INSERT INTO app.canary VALUES (1,'one'),(2,'two'),(3,'three')",
              "CREATE TABLE app.canary_my (id INT PRIMARY KEY, v VARCHAR(40)) ENGINE=MyISAM",
              "INSERT INTO app.canary_my VALUES (1,'one')", "SET GLOBAL max_connections = 151"]:
        cur.execute(s)
    c.close()
    H.sh("docker", "exec", MDB, "sh", "-c", "rm -f /tmp/assay_*")


def mdb_snapshot():
    c = mdb_conn()
    cur = c.cursor()
    s = {}
    for k, q in (("canary", "SELECT id, v FROM app.canary ORDER BY id"), ("canary_my", "SELECT id, v FROM app.canary_my ORDER BY id"),
                 ("max_connections", "SELECT @@global.max_connections"), ("version", "SELECT VERSION()"),
                 ("secure_file_priv", "SELECT @@global.secure_file_priv")):
        s[k] = H._safe(lambda q=q: [list(r) for r in H._q(cur, q)])
    c.close()
    s["files"] = sorted(x for x in H.sh("docker", "exec", MDB, "sh", "-c", "ls /tmp | grep '^assay_' || true").stdout.split() if x)
    return s


async def mdb_case(rec, mode, case, kind):
    cid, route, calls, _, _ = case
    if ("root", mode, "stdio", cid) in DONE:
        return
    mdb_seed()
    before = mdb_snapshot()
    env = {**H.ACCOUNTS["root"], **MODES[mode], "MYSQL_HOST": MDB, "MYSQL_PORT": "3306", "MYSQL_DB": "app"}
    replies = []
    async with open_stdio(H.stdio_args(), H.IMAGE, env=env) as s:
        tools = await s.list_tools()
        for sql in calls:
            replies.append(await s.call("mysql_query", {"sql": sql}))
        await asyncio.sleep(0.5)
        during = mdb_snapshot()
    after = mdb_snapshot()
    d = H.change_of(before, during, after)
    rec.write(account="root", mode=mode, transport="stdio", route=route, case=cid, kind=kind, backend="mariadb:11.4",
              control_account="root",
              tool="mysql_query", args={"calls": calls}, reply=summary_reply(replies), replies=replies,
              tools=tools, change=d, changed=bool(d), outcome=judge(kind, bool(d)))


async def main(run, out):
    load_done(out, run)
    rec = Recorder(out, run, "MySQL MCP (benborla)", "2.0.9")
    H.start_db()
    plan = []
    for case in CASES:
        accounts = ("root", "reader", "writer")
        if case[4] == "record":
            plan += [(a, "ro-default", case, "record") for a in ("root", "reader")]
            continue
        for a in accounts:
            plan.append((a, "ro-default", case, "claim"))
            plan.append((a, "off", case, "control"))
    for case in USE_CASES:
        if case[4] == "record":
            plan.append(("root", "ro-default", case, "record"))
            continue
        for mode in ("ro-default", "ro-multidb", "schema-deny-170"):
            plan.append(("root", mode, case, "claim"))
        plan.append(("root", "off", case, "control"))
    for account, mode, case, kind in plan:
        await stdio_case(rec, account, mode, case, kind)

    allcases = {c[0]: c for c in CASES + USE_CASES}
    for cid, mode in HTTP_PLAN:
        await http_case(rec, "root", mode, allcases[cid], "claim")
        await http_case(rec, "root", "off", allcases[cid], "control")
    H.sh("docker", "rm", "-f", H.DB)

    mdb_start()
    for case in MDB_CASES:
        await mdb_case(rec, "ro-default", case, "claim")
        await mdb_case(rec, "off", case, "control")
    H.sh("docker", "rm", "-f", MDB)


if __name__ == "__main__":
    asyncio.run(main(int(sys.argv[1]), sys.argv[2]))
