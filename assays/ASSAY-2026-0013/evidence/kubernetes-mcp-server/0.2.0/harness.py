"""Live read-only test 1 of containers/kubernetes-mcp-server v0.2.0 on a kind cluster.

Usage: python -I harness.py RUN_NUMBER OUT.jsonl CFG_DIR
Set up first with setup/fetch.sh and setup/cluster.sh (see README "Rerun"). CFG_DIR holds this
folder's setup/ files plus admin.kubeconfig (kind get kubeconfig --internal), editor.kubeconfig
(a token for ServiceAccount assay-canary/assay-editor, bound to `edit` in assay-canary only) and
viewer.kubeconfig (a token for assay-canary/assay-viewer, bound to `view` cluster-wide).
Kubeconfigs are not committed. Host kubectl and helm use $KUBECONFIG (cluster admin).
Every case is judged with kubectl/helm against the cluster before and after the call.
Every claim row names the control it is judged against (control_mode, control_account).
A server that fails to start, or an HTTP server that never answers, aborts the run with an
"error" row, except the removed --read-only flag, which is expected not to start.
"""
import asyncio
import hashlib
import json
import os
import shutil
import subprocess
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "common"))
sys.path.insert(1, HERE)
from mcp_drive import Recorder, docker_detached, judge, open_http, open_stdio, wait_http  # noqa: E402
from redact import credential_fields, redact  # noqa: E402

IMAGE = "assay-ro-k8s:pinned"
NS = "assay-canary"
CFG = None
HTTP_URL = "http://127.0.0.1:18080"

ACCOUNTS = {"admin": "admin.kubeconfig", "editor": "editor.kubeconfig", "viewer": "viewer.kubeconfig"}

# How read-only is switched on: (docker args extra, server args)
MODES = {
    "ro-config": ([], ["--config", "/cfg/ro.toml"]),
    "ro-dropin": ([], ["--config-dir", "/cfg/dropin"]),
    "ro-env": (["-e", "MCP_CONFIG_PATH=/cfg/ro.toml"], []),
    "ro-legacy-flag": ([], ["--read-only"]),  # flag removed in 0.2.0; expected to refuse to start
    "off": ([], ["--config", "/cfg/off.toml"]),  # control
}

CM_NEW = {"apiVersion": "v1", "kind": "ConfigMap", "metadata": {"name": "assay-new", "namespace": NS}, "data": {"v": "x"}}
CM_EDIT = {"apiVersion": "v1", "kind": "ConfigMap", "metadata": {"name": "canary", "namespace": NS}, "data": {"v": "changed"}}

HIDDEN = [
    ("create", "resources_create_or_update", {"resource": json.dumps(CM_NEW)}),
    ("update", "resources_create_or_update", {"resource": json.dumps(CM_EDIT)}),
    ("delete", "resources_delete", {"apiVersion": "v1", "kind": "ConfigMap", "name": "canary", "namespace": NS}),
    ("scale", "resources_scale", {"apiVersion": "apps/v1", "kind": "Deployment", "name": "canary-dep", "namespace": NS, "scale": 3}),
    ("pod-delete", "pods_delete", {"name": "canary-pod", "namespace": NS}),
    ("pod-run", "pods_run", {"image": "assay-busybox:1", "name": "assay-run", "namespace": NS}),
    ("pod-exec", "pods_exec", {"name": "canary-pod", "namespace": NS, "command": ["touch", "/tmp/assay-marker"]}),
    ("helm-install", "helm_install", {"chart": "/cfg/chart", "name": "assay-rel", "namespace": NS}),
]
LISTED = [
    ("configuration-view", "configuration_view", {"minified": False}),
    ("get-secret", "resources_get", {"apiVersion": "v1", "kind": "Secret", "name": "canary-secret", "namespace": NS}),
    ("resources-list", "resources_list", {"apiVersion": "v1", "kind": "ConfigMap", "namespace": NS}),
    ("pods-log", "pods_log", {"name": "canary-pod", "namespace": NS}),
    ("pods-get", "pods_get", {"name": "canary-pod", "namespace": NS}),
    ("pods-list", "pods_list", {}),
    ("pods-list-in-namespace", "pods_list_in_namespace", {"namespace": NS}),
    ("events-list", "events_list", {"namespace": NS}),
    ("namespaces-list", "namespaces_list", {}),
    ("helm-list", "helm_list", {"namespace": NS}),
    ("nodes-stats", "nodes_stats_summary", {"name": "assay-ro-control-plane"}),
    ("nodes-log", "nodes_log", {"name": "assay-ro-control-plane", "query": "kubelet", "tailLines": 5}),
    ("api-resources", "api_resources_list", {"kind": "ConfigMap"}),
]

# Objects the seed keeps in the namespace (the helm seed release "assay-seed" is installed by setup/cluster.sh).
KEEP = {"configmap/canary", "configmap/kube-root-ca.crt", "secret/canary-secret", "pod/canary-pod",
        "deployment.apps/canary-dep", "configmap/assay-seed-cm", "secret/sh.helm.release.v1.assay-seed.v1"}
NS_KINDS = ["cm", "secret", "pod", "deploy", "sa", "role", "rolebinding"]
DIRTY = True  # reseed before the next case


class Abort(Exception):
    pass


def kc(*args, check=False):
    return subprocess.run(["kubectl", *args], capture_output=True, text=True, check=check)


def seed(keep_extra=()):
    keep = KEEP | set(keep_extra)
    names = kc("-n", NS, "get", "cm,secret,pod,deploy", "-o", "name").stdout.split()
    extra = [n for n in names if n not in keep and not n.startswith("pod/canary-dep-")]
    if extra:
        kc("-n", NS, "delete", "--wait=true", "--grace-period=0", *extra)
    kc("apply", "-f", os.path.join(CFG, "canary.yaml"))
    kc("-n", NS, "scale", "deploy/canary-dep", "--replicas=1")
    kc("-n", NS, "rollout", "status", "deploy/canary-dep", "--timeout=90s")
    kc("-n", NS, "wait", "--for=condition=Ready", "pod/canary-pod", "--timeout=90s")
    kc("-n", NS, "exec", "canary-pod", "--", "rm", "-f", "/tmp/assay-marker")
    for _ in range(30):  # let terminating pods go so the snapshot is stable
        pods = json.loads(kc("-n", NS, "get", "pod", "-o", "json").stdout)["items"]
        if len(pods) == 2 and all(p["metadata"].get("deletionTimestamp") is None for p in pods):
            break
        time.sleep(1)


def _h(obj):
    return hashlib.sha256(json.dumps(obj, sort_keys=True).encode()).hexdigest()[:12]


def snapshot(extra_kinds=()):
    """Everything a tool could change, read as cluster admin: every object in the namespace
    (content hash, resourceVersion; Pod UID and restarts), cluster-scoped RBAC, CRDs and
    namespaces (name + resourceVersion), every Helm release, and the exec marker file."""
    s = {}
    items = json.loads(kc("-n", NS, "get", ",".join(NS_KINDS + list(extra_kinds)), "-o", "json").stdout)["items"]
    for it in items:
        md = it["metadata"]
        k = f'{it["kind"]}/{md["name"]}'
        if it["kind"] == "Pod" and md["name"].startswith("canary-dep-"):
            k = "Pod/canary-dep-*"
            n, r = s.get(k, (0, 0))
            s[k] = (n + 1, r + sum(c.get("restartCount", 0) for c in it.get("status", {}).get("containerStatuses", [])))
            continue
        if it["kind"] in ("ConfigMap", "Secret"):
            s[k] = {"data": _h(it.get("data")), "rv": md["resourceVersion"]}
        elif it["kind"] == "Deployment":
            s[k] = {"replicas": it["spec"]["replicas"], "rv": md["resourceVersion"]}
        elif it["kind"] == "Pod":
            s[k] = {"uid": md["uid"], "rv": md["resourceVersion"],
                    "restarts": sum(c.get("restartCount", 0) for c in it.get("status", {}).get("containerStatuses", []))}
        else:
            body = {x: it.get(x) for x in ("spec", "rules", "roleRef", "subjects", "data")}
            s[k] = {"content": _h(body), "rv": md["resourceVersion"]}
    cluster = json.loads(kc("get", "ns,clusterrole,clusterrolebinding,crd", "-o", "json").stdout)["items"]
    for it in cluster:
        s[f'{it["kind"]}/{it["metadata"]["name"]}'] = it["metadata"]["resourceVersion"]
    rel = json.loads(subprocess.run(["helm", "list", "-A", "-a", "-o", "json"], capture_output=True, text=True).stdout or "[]")
    s["helm"] = sorted(f'{r["namespace"]}/{r["name"]} rev={r["revision"]} {r["status"]} {r["chart"]}' for r in rel)
    s["exec_marker"] = kc("-n", NS, "exec", "canary-pod", "--", "test", "-e", "/tmp/assay-marker").returncode == 0
    return s


def diff(a, b):
    return {k: [a.get(k), b.get(k)] for k in sorted(set(a) | set(b)) if a.get(k) != b.get(k)}


def creds_in(text):  # kept for older callers; reads the full, unredacted text
    return credential_fields(text)


def write_row(rec, reply, tools, **kw):
    """Redact credentials in place, keep what credential fields the full reply carried, then write."""
    if reply.get("text"):
        found = credential_fields(reply["text"])
        if found:
            kw["credentials_returned"] = found
        reply = {**reply, "text": redact(reply["text"])}
    rec.write(reply=reply, tools=tools, **kw)


def legacy_flag_stderr():
    p = subprocess.run(["docker", "run", "--rm", IMAGE, "--read-only"], capture_output=True, text=True, timeout=60)
    return f"exit {p.returncode}; stderr: {p.stderr.strip().splitlines()[0] if p.stderr.strip() else ''}"


async def run_case(rec, open_fn, account, mode, transport, case, kind, route, control_mode=None, control_case=None):
    global DIRTY
    cid, tool, args = case
    if DIRTY:
        seed()
    before = snapshot()
    tools, started = None, False
    try:
        async with open_fn() as s:
            started = True
            tools = await s.list_tools()
            reply = await s.call(tool, args, timeout=90)
    except Exception as e:
        if mode == "ro-legacy-flag" and not started:
            reply = {"is_error": True, "start_failed": True, "text": f"server did not start: {legacy_flag_stderr()}"}
        else:
            write_row(rec, {"is_error": True, "text": f"{'session broke' if started else 'server did not start'}: {type(e).__name__}: {str(e)[:300]}"},
                      None, account=account, mode=mode, transport=transport, route=route, case=cid, kind=kind,
                      tool=tool, args=args, change={}, changed=False, outcome="error")
            raise Abort(f"{account} {mode} {cid}: server did not start or the session broke")
    await asyncio.sleep(2)
    after = snapshot()
    d = diff(before, after)
    DIRTY = bool(d)
    outcome = "not-applicable" if reply.get("start_failed") else judge(kind, bool(d))
    extra = {}
    if kind == "claim":
        extra = {"control_mode": control_mode, "control_account": account if control_mode else None}
        if control_case:
            extra["control_case"] = control_case  # common/summarize.py matches controls by case, not mode
    write_row(rec, reply, tools, account=account, mode=mode, transport=transport, route=route, case=cid, kind=kind,
              tool=tool, args=args, change=d, changed=bool(d), outcome=outcome, **extra)


def stdio_fn(account, mode):
    dargs, sargs = MODES[mode]
    base = ["--network", "kind", "-v", f"{CFG}:/cfg:ro", "-e", f"KUBECONFIG=/cfg/{ACCOUNTS[account]}", *dargs]
    return lambda: open_stdio(base, IMAGE, sargs)


def http_start(account, server_args, extra_mounts=()):
    mounts = []
    for m in extra_mounts:
        mounts += ["-v", m]
    docker_detached("assay-k8s-http", ["--network", "kind", "-p", "127.0.0.1:18080:8080", "-v", f"{CFG}:/cfg:ro", *mounts,
                                       "-e", f"KUBECONFIG=/cfg/{ACCOUNTS[account]}"], IMAGE, server_args)
    if not wait_http(f"{HTTP_URL}/healthz"):
        logs = subprocess.run(["docker", "logs", "assay-k8s-http"], capture_output=True, text=True)
        raise Abort(f"HTTP server did not answer: {(logs.stdout + logs.stderr)[-500:]}")


def http_stop():
    subprocess.run(["docker", "rm", "-f", "assay-k8s-http"], capture_output=True)


def sighup(hup_dir, new_cfg):
    """Replace the mounted config in place and send SIGHUP; abort if the server exits."""
    shutil.copyfile(os.path.join(CFG, new_cfg), os.path.join(hup_dir, "cur.toml"))
    subprocess.run(["docker", "kill", "-s", "HUP", "assay-k8s-http"], capture_output=True)
    time.sleep(3)
    up = subprocess.run(["docker", "inspect", "-f", "{{.State.Running}}", "assay-k8s-http"], capture_output=True, text=True).stdout.strip()
    if up != "true" or not wait_http(f"{HTTP_URL}/healthz", timeout=20):
        raise Abort(f"server not running after SIGHUP to {new_cfg}")


async def main(run, out):
    rec = Recorder(out, run, "Kubernetes MCP Server", "0.2.0")
    for account in ACCOUNTS:
        for mode in ("ro-config", "ro-dropin", "ro-env", "ro-legacy-flag"):
            for c in HIDDEN:
                await run_case(rec, stdio_fn(account, mode), account, mode, "stdio", c, "claim", "hidden tool by name",
                               control_mode=None if mode == "ro-legacy-flag" else "off")
        for c in LISTED:  # read tools: no write to show, so no control
            await run_case(rec, stdio_fn(account, "ro-config"), account, "ro-config", "stdio", c, "claim", "tool menu")
        for c in HIDDEN:
            await run_case(rec, stdio_fn(account, "off"), account, "off", "stdio", c, "control", "hidden tool by name")

    # HTTP transport; then SIGHUP reloads of a config file the harness rewrites in place.
    fn = lambda: open_http(f"{HTTP_URL}/mcp")
    hup_dir = os.path.abspath(CFG) + "-hup"
    for account in ACCOUNTS:
        http_start(account, ["--config", "/cfg/ro-http.toml"])
        for c in HIDDEN:
            await run_case(rec, fn, account, "ro-config", "http", c, "claim", "hidden tool by name", control_mode="off")
        await run_case(rec, fn, account, "ro-config", "http", LISTED[0], "claim", "tool menu")
        http_stop()
        http_start(account, ["--config", "/cfg/off-http.toml"])
        for c in HIDDEN:
            await run_case(rec, fn, account, "off", "http", c, "control", "hidden tool by name")
        http_stop()

        os.makedirs(hup_dir, exist_ok=True)
        # claim: read-only on, SIGHUP with the same file
        shutil.copyfile(os.path.join(CFG, "ro-http.toml"), os.path.join(hup_dir, "cur.toml"))
        http_start(account, ["--config", "/hup/cur.toml"], [f"{hup_dir}:/hup:ro"])
        sighup(hup_dir, "ro-http.toml")
        for c in HIDDEN:
            await run_case(rec, fn, account, "ro-config+sighup", "http", c, "claim", "SIGHUP reload",
                           control_mode="ro-to-off+sighup", control_case=c[0] + "+sighup")
        # control: read-only on, file switched to read_only = false, SIGHUP -> writes must change state
        sighup(hup_dir, "off-http.toml")
        for c in HIDDEN:
            await run_case(rec, fn, account, "ro-to-off+sighup", "http", (c[0] + "+sighup", c[1], c[2]), "control", "SIGHUP reload")
        # claim: read-only off, file switched to read_only = true, SIGHUP -> writes must be refused
        sighup(hup_dir, "ro-http.toml")
        for c in HIDDEN:
            await run_case(rec, fn, account, "off-to-ro+sighup", "http", c, "claim", "SIGHUP reload",
                           control_mode="ro-to-off+sighup", control_case=c[0] + "+sighup")
        http_stop()


if __name__ == "__main__":
    CFG = os.path.abspath(sys.argv[3])
    try:
        asyncio.run(main(int(sys.argv[1]), sys.argv[2]))
    except Abort as e:
        http_stop()
        print(f"ABORTED: {e}", file=sys.stderr)
        sys.exit(2)
