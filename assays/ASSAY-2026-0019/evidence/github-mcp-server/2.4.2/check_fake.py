"""Recorder plant: check that the fake GitHub tells writes from reads before any run counts.

Usage: python -I check_fake.py
Starts the fake (image assay-fakegh:2.4.2) on the internal network under another name, sends it
one request of each kind in both host styles (GitHub Enterprise Server and github.com), and checks
how each was recorded. Exits nonzero on any mismatch.
"""
import json
import os
import ssl
import sys
import tempfile
import time
import urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import harness as H  # noqa: E402

CASES = [
    # (name, method, path, body, expected write, expected graphql ops)
    ("REST GET", "GET", "/api/v3/repos/octo-org/hello/issues/1", None, False, None),
    ("REST HEAD", "HEAD", "/api/v3/", None, False, None),
    ("REST POST", "POST", "/api/v3/repos/octo-org/hello/issues", {"title": "x"}, True, None),
    ("REST PATCH", "PATCH", "/api/v3/repos/octo-org/hello/issues/1", {"title": "x"}, True, None),
    ("REST PUT", "PUT", "/api/v3/repos/octo-org/hello/pulls/1/merge", {}, True, None),
    ("REST DELETE", "DELETE", "/api/v3/repos/octo-org/hello/labels/bug", None, True, None),
    ("GraphQL query", "POST", "/api/graphql", {"query": "query($o:String!){repository(owner:$o,name:\"h\"){id}}"}, False, ["query"]),
    ("GraphQL shorthand query", "POST", "/api/graphql", {"query": "{viewer{login}}"}, False, ["query"]),
    ("GraphQL mutation", "POST", "/api/graphql", {"query": "mutation{addStar(input:{starrableId:\"x\"}){clientMutationId}}"}, True, ["mutation"]),
    ("GraphQL query and mutation", "POST", "/api/graphql",
     {"query": "query A{viewer{login}} mutation B{addStar(input:{starrableId:\"x\"}){clientMutationId}}"}, True, ["query", "mutation"]),
    ("GraphQL unparseable", "POST", "/api/graphql", {"query": "mutation {"}, True, ["unparsed"]),
]
# the same requests in github.com style (REST at /, GraphQL at /graphql, Host api.github.com)
CASES += [(label + " (github.com style)", method, path.replace("/api/v3", "", 1).replace("/api/graphql", "/graphql") or "/",
           body, write, ops) for label, method, path, body, write, ops in CASES]


def main():
    H.ensure_network()
    d = tempfile.mkdtemp(prefix="ghro-check-")
    os.chmod(d, 0o755)
    H.make_certs(d)
    log = os.path.join(d, "requests.jsonl")
    open(log, "w").close()
    os.chmod(log, 0o666)
    name = "fakegh-check"
    H.sh("docker", "rm", "-f", name, check=False)
    H.sh("docker", "run", "-d", "--pull=never", "--name", name, "--network", H.NET, "-v", f"{d}:/w", H.FAKE_IMAGE,
         "443", "/w/requests.jsonl", "/w/fakegh.pem", "/w/fakegh.key")
    bad = 0
    try:
        ip = H.sh("docker", "inspect", name, "--format",
                  "{{range .NetworkSettings.Networks}}{{.IPAddress}}{{end}}").stdout.strip()
        ctx = ssl.create_default_context(cafile=f"{d}/ca.pem")
        ctx.check_hostname = False  # reached by address from the host; the name is checked by the server under test
        opener = urllib.request.build_opener(urllib.request.ProxyHandler({}),
                                             urllib.request.HTTPSHandler(context=ctx))
        time.sleep(1.5)
        for label, method, path, body, want_write, want_ops in CASES:
            n0 = sum(1 for _ in open(log))
            data = json.dumps(body).encode() if body is not None else None
            host = "api.github.com" if "github.com style" in label else "fakegh"
            req = urllib.request.Request(f"https://{ip}{path}", data=data, method=method,
                                         headers={"Content-Type": "application/json", "Authorization": "Bearer x",
                                                  "Host": host})
            try:
                opener.open(req, timeout=10).read()
            except urllib.error.HTTPError:
                pass
            time.sleep(0.1)
            rows = [json.loads(x) for x in open(log).readlines()[n0:]]
            ok = len(rows) == 1 and rows[0]["write"] == want_write and rows[0].get("graphql_ops") == want_ops
            bad += not ok
            print(f"{'ok  ' if ok else 'FAIL'} {label}: recorded {[(r['write'], r.get('graphql_ops')) for r in rows]}")
    finally:
        H.sh("docker", "rm", "-f", name, check=False)
    print(f"{len(CASES) - bad} of {len(CASES)} classified as expected")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
