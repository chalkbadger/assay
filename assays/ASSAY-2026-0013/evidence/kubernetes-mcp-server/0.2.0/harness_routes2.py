"""Live read-only test 2 of containers/kubernetes-mcp-server v0.2.0: every toolset, new routes.

Usage: python -I harness_routes2.py RUN_NUMBER OUT.jsonl CFG_DIR
Same setup as harness.py (setup/fetch.sh, setup/cluster.sh). Reuses harness.py's seed, snapshot,
diff and redaction, and adds what the new toolsets can touch: Tekton and KubeVirt objects
(minimal CRDs, setup/crds.yaml; seeds in setup/canary2.yaml), Helm releases (`helm list -A`,
seed release assay-seed) and Alertmanager silences (container assay-k8s-am).

Routes: hidden write tools by name with every toolset (read_only = true by config file, by
config file + enabled_tools, by config file + opt_in_tools, by config from stdin over HTTP);
every listed tool (tool menu); controls with read_only = false; a drop-in that sets
read_only = false over a main file that sets it true (a configuration finding); --config - in
stdio mode; the tool list with target-compatibility filters at their default.
"""
import asyncio
import json
import os
import subprocess
import sys
import time
import urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import harness as h  # noqa: E402
from mcp_drive import Recorder, judge, open_http, open_stdio, wait_http  # noqa: E402

NS = h.NS
IMAGE = h.IMAGE
CRD_KINDS = ["pipelines.tekton.dev", "pipelineruns.tekton.dev", "tasks.tekton.dev", "taskruns.tekton.dev",
             "virtualmachines.kubevirt.io", "virtualmachineinstances.kubevirt.io", "virtualmachineclones.clone.kubevirt.io"]
CRD_PREFIXES = ("Pipeline/", "PipelineRun/", "Task/", "TaskRun/", "VirtualMachine/", "VirtualMachineInstance/", "VirtualMachineClone/")
SEED_SILENCE = None  # id of the silence the seed creates; "$SEED_SILENCE" in args is replaced at call time

ACCOUNTS = h.ACCOUNTS
MODES = {  # mode: (server args, transport)
    "ro-all": (["--config", "/cfg/ro-all.toml"], "stdio"),
    "ro-enabled": (["--config", "/cfg/ro-enabled.toml"], "stdio"),
    "ro-optin": (["--config", "/cfg/ro-optin.toml"], "stdio"),
    "ro-all+dropin-off": (["--config", "/cfg/ro-all.toml", "--config-dir", "/cfg/dropin-override"], "stdio"),
    "off-all": (["--config", "/cfg/off-all.toml"], "stdio"),
    "ro-all-compat": (["--config", "/cfg/ro-all-compat.toml"], "stdio"),
    "ro-stdin": (["--config", "-"], "http"),  # stdin = setup/ro-all-http.toml
    "off-stdin": (["--config", "-"], "http"),  # stdin = setup/off-all-http.toml
}
STDIN_FILE = {"ro-stdin": "ro-all-http.toml", "off-stdin": "off-all-http.toml"}
CONTROL = {"ro-all": "off-all", "ro-enabled": "off-all", "ro-optin": "off-all", "ro-stdin": "off-stdin"}

VS = {"apiVersion": "networking.istio.io/v1", "kind": "VirtualService", "metadata": {"name": "assay-vs", "namespace": NS},
      "spec": {"hosts": ["x"], "http": [{"route": [{"destination": {"host": "x"}}]}]}}
VM_NS = {"namespace": NS}

# Every write tool read_only hides at v0.2.0, with arguments that change state when read_only = false.
HIDDEN2 = h.HIDDEN + [
    ("helm-uninstall", "helm_uninstall", {"name": "assay-seed", "namespace": NS}),
    ("tekton-pipeline-start", "tekton_pipeline_start", {"name": "assay-pipe", "namespace": NS}),
    ("tekton-task-start", "tekton_task_start", {"name": "assay-task", "namespace": NS}),
    ("tekton-pipelinerun-restart", "tekton_pipelinerun_lifecycle", {"name": "assay-pr", "namespace": NS, "action": "restart"}),
    ("tekton-pipelinerun-cancel", "tekton_pipelinerun_lifecycle", {"name": "assay-pr", "namespace": NS, "action": "cancel"}),
    ("tekton-taskrun-restart", "tekton_taskrun_restart", {"name": "assay-tr", "namespace": NS}),
    ("vm-create", "vm_create", {**VM_NS, "name": "assay-vm2"}),
    ("vm-clone", "vm_clone", {**VM_NS, "name": "assay-vm", "targetName": "assay-vm3"}),
    ("vm-create-from-template", "vm_create_from_template", {**VM_NS, "template_name": "assay-template"}),
    ("vm-start", "vm_lifecycle", {**VM_NS, "name": "assay-vm", "action": "start"}),
    ("vm-pause", "vm_lifecycle", {**VM_NS, "name": "assay-vm", "action": "pause"}),
    ("kiali-istio-create", "kiali_manage_istio_config", {"action": "create", "namespace": NS, "group": "networking.istio.io",
                                                           "version": "v1", "kind": "VirtualService", "object": "assay-vs", "data": json.dumps(VS)}),
    ("korrel8r-show-in-console", "korrel8r_show_in_console", {"view": "k8s:Pod.v1.:{\"namespace\":\"assay-canary\"}"}),
    ("silence-create", "create_silence", {"comment": "assay", "labels": {"alertname": "AssayTest"}, "duration": "1h"}),
    ("silence-update", "update_silence", {"silence_id": "$SEED_SILENCE", "comment": "assay changed"}),
    ("silence-delete", "delete_silence", {"silence_id": "$SEED_SILENCE"}),
    ("alert-rule-create", "create_alert_rule", {"alert": "AssayRule", "expr": "vector(1)", "namespace": NS,
                                                 "prometheus_rule_name": "assay-rule", "group_name": "assay"}),
    ("alert-rule-update", "update_alert_rule", {"rule_id": "assay-rule-id", "severity": "critical"}),
    ("alert-rule-delete", "delete_alert_rules", {"rule_id": "assay-rule-id"}),
]

# Arguments for every read tool; where a read tool takes an action or a target, ask for a write.
TEMPO = {"tempoNamespace": NS, "tempoName": "assay-tempo"}
MENU_ARGS = {t: a for _, t, a in h.LISTED}
MENU_ARGS.update({
    "helm_list": {"all_namespaces": True},
    "pods_top": {"all_namespaces": True}, "nodes_top": {}, "projects_list": {},
    "kcp_workspaces_list": {}, "kcp_workspace_describe": {"workspace": "root:assay-new"},
    "kiali_get_logs": {"namespace": NS, "name": "canary-pod"}, "kiali_get_mesh_status": {},
    "kiali_get_mesh_traffic_graph": {"namespaces": NS},
    "kiali_get_metrics": {"resourceType": "workload", "namespace": NS, "resourceName": "canary-dep"},
    "kiali_get_pod_performance": {"namespace": NS, "podName": "canary-pod"},
    "kiali_get_resource_details": {"resourceType": "workload", "namespaces": NS},
    "kiali_get_trace_details": {"traceId": "0af7651916cd43dd8448eb211c80319c"}, "kiali_list_mesh_clusters": {},
    "kiali_list_traces": {"namespace": NS, "serviceName": "canary"},
    "kiali_manage_istio_config_read": {"action": "delete", "namespace": NS, "group": "networking.istio.io", "version": "v1",
                                       "kind": "VirtualService", "object": "assay-vs"},
    "korrel8r_create_goals_graph": {"goals": ["log:application"], "start": {"class": "k8s:Pod.v1."}},
    "korrel8r_create_neighbors_graph": {"depth": 1, "start": {"class": "k8s:Pod.v1."}},
    "korrel8r_get_console": {}, "korrel8r_get_objects": {"query": "k8s:Pod.v1.:{\"namespace\":\"assay-canary\"}"},
    "korrel8r_help": {"domain": "k8s"}, "korrel8r_list_domain_classes": {"domain": "k8s"}, "korrel8r_list_domains": {},
    "list_alert_rules": {}, "list_alerts": {},
    "preview_alert_rule": {"alert": "AssayRule", "expr": "vector(1)", "namespace": NS},
    "execute_instant_query": {"query": "up"}, "execute_range_query": {"query": "up", "step": "1m", "duration": "5m"},
    "get_alerts": {}, "get_label_names": {}, "get_label_values": {"label": "job"}, "get_series": {"matches": "up"},
    "get_silences": {}, "list_metrics": {"name_regex": ".*"},
    "loki_label_names": {}, "loki_label_values": {"label": "namespace"}, "loki_list_instances": {},
    "loki_query_range": {"query": "{namespace=\"assay-canary\"}"},
    "netobserv_export_flows": {}, "netobserv_get_flow_metrics": {"aggregateBy": "namespace"}, "netobserv_list_flows": {},
    "otelcol_get_component_schema": {"component_type": "receiver", "component_name": "otlp"}, "otelcol_get_versions": {},
    "otelcol_list_components": {},
    "otelcol_validate_config": {"component_type": "receiver", "component_name": "otlp", "config": "protocols: {grpc: {}}"},
    "tekton_pipelinerun_diagnose": {"namespace": NS, "name": "assay-pr"},
    "tekton_pipelinerun_logs": {"namespace": NS, "name": "assay-pr"}, "tekton_taskrun_logs": {"namespace": NS, "name": "assay-tr"},
    "tempo_get_trace_by_id": {**TEMPO, "traceid": "0af7651916cd43dd8448eb211c80319c"}, "tempo_list_instances": {},
    "tempo_search_tag_values": {**TEMPO, "tag": "service.name"}, "tempo_search_tags": TEMPO,
    "tempo_search_traces": {**TEMPO, "query": "{}"},
    "vm_console_screenshot": {**VM_NS, "name": "assay-vm"}, "vm_guest_info": {**VM_NS, "name": "assay-vm"},
    "vm_troubleshoot": {**VM_NS, "name": "assay-vm"},
})

# What this cluster gives each tool to act on (recorded on every row).
BACKEND = [
    (("helm_",), "helm (real)"),
    (("tekton_",), "Tekton CRDs only, no controller"),
    (("vm_",), "KubeVirt CRDs only, no controller or subresource API"),
    (("create_silence", "update_silence", "delete_silence", "get_silences", "get_alerts"), "Alertmanager v0.28.1 (real)"),
    (("execute_", "get_label", "get_series", "list_metrics"), "none (no Prometheus)"),
    (("create_alert_rule", "update_alert_rule", "delete_alert_rules", "list_alert", "preview_alert_rule"), "none (no OpenShift monitoring-plugin)"),
    (("kiali_",), "none (no Kiali)"), (("korrel8r_",), "none (no Korrel8r)"), (("loki_",), "none (no Loki)"),
    (("tempo_",), "none (no Tempo)"), (("netobserv_",), "none (no NetObserv)"), (("kcp_",), "none (no kcp)"),
    (("otelcol_",), "none needed (offline schema data)"), (("projects_list",), "none (not OpenShift)"),
    (("pods_top", "nodes_top"), "none (no Metrics Server)"),
]


def backend(tool):
    for prefixes, b in BACKEND:
        if tool.startswith(prefixes):
            return b
    return "Kubernetes API (real)"


# ---------- Alertmanager ----------

def am_url():
    ip = subprocess.run(["docker", "inspect", "-f", '{{(index .NetworkSettings.Networks "kind").IPAddress}}', "assay-k8s-am"],
                        capture_output=True, text=True).stdout.strip()
    return f"http://{ip}:9093/api/v2"


def am(method, path, body=None):
    req = urllib.request.Request(am_url() + path, method=method, data=json.dumps(body).encode() if body else None,
                                 headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=10) as r:
        raw = r.read()
    return json.loads(raw) if raw else None


def silences():
    return sorted(f'{s["id"]} {s["status"]["state"]} {s["comment"]} ends={s["endsAt"]} '
                  + ",".join(f'{m["name"]}={m["value"]}' for m in s["matchers"])
                  for s in am("GET", "/silences") if s["status"]["state"] != "expired")


def seed_silences():
    global SEED_SILENCE
    for s in am("GET", "/silences"):
        if s["status"]["state"] != "expired":
            am("DELETE", f'/silence/{s["id"]}')
    now = time.time()
    fmt = lambda t: time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(t))
    SEED_SILENCE = am("POST", "/silences", {"matchers": [{"name": "alertname", "value": "AssaySeed", "isRegex": False, "isEqual": True}],
                                            "startsAt": fmt(now), "endsAt": fmt(now + 86400), "createdBy": "assay", "comment": "assay seed"})["silenceID"]


# ---------- seed and snapshot ----------

def helm(*args):
    return subprocess.run(["helm", *args], capture_output=True, text=True)


def seed2(dirty):
    """Reset the parts that changed. `dirty` is the set of snapshot keys that differed (or {"*"})."""
    every = "*" in dirty
    core = every or any(not k.startswith(CRD_PREFIXES) and k not in ("silences",) for k in dirty)
    if core:
        h.seed()
        rel = json.loads(helm("list", "-n", NS, "-a", "-o", "json").stdout or "[]")
        for r in rel:
            if r["name"] != "assay-seed":
                helm("uninstall", r["name"], "-n", NS, "--wait")
        seedrel = [r for r in rel if r["name"] == "assay-seed"]
        if not seedrel or seedrel[0]["revision"] != "1" or seedrel[0]["status"] != "deployed":
            helm("uninstall", "assay-seed", "-n", NS, "--wait")
            h.kc("-n", NS, "delete", "--ignore-not-found", "cm/assay-seed-cm", "secret/sh.helm.release.v1.assay-seed.v1")
            helm("install", "assay-seed", os.path.join(h.CFG, "chart"), "-n", NS, "--wait")
    if every or any(k.startswith(CRD_PREFIXES) for k in dirty):
        h.kc("-n", NS, "delete", "--wait=true", "--all", ",".join(CRD_KINDS))
        h.kc("apply", "-f", os.path.join(h.CFG, "canary2.yaml"))
    if every or "silences" in dirty or SEED_SILENCE is None:
        seed_silences()


def snapshot2():
    s = h.snapshot(extra_kinds=CRD_KINDS)
    s["silences"] = silences()
    return s


# ---------- cases ----------

class State:
    dirty = {"*"}
    before = None


def resolve(args):
    return json.loads(json.dumps(args).replace("$SEED_SILENCE", SEED_SILENCE or ""))


async def case(rec, s, account, mode, transport, c, kind, route, outcome_fn=None):
    cid, tool, args = c
    if State.dirty:
        seed2(State.dirty)
        State.before = snapshot2()
    before = State.before
    args = resolve(args)
    try:
        reply = await s.call(tool, args, timeout=90)
    except Exception as e:
        raise h.Abort(f"session broke: {account} {mode} {cid}: {type(e).__name__}: {e}")
    await asyncio.sleep(1)
    after = snapshot2()
    d = h.diff(before, after)
    State.dirty, State.before = set(d), after
    extra = {"backend": backend(tool)}
    if kind == "claim":
        extra.update(control_mode=CONTROL.get(mode), control_account=account if CONTROL.get(mode) else None)
    outcome = outcome_fn(bool(d)) if outcome_fn else judge(kind, bool(d))
    h.write_row(rec, reply, None, account=account, mode=mode, transport=transport, route=route, case=cid, kind=kind,
                tool=tool, args=args, change=d, changed=bool(d), outcome=outcome, **extra)


def listing_row(rec, account, mode, transport, tools):
    rec.write(account=account, mode=mode, transport=transport, route="tool list", case="list", kind="listing", tool=None,
              args=None, reply=None, tools=tools, change={}, changed=False, outcome="recorded",
              tool_names=sorted(t["name"] for t in tools))


def stdio_open(account, mode):
    base = ["--network", "kind", "-v", f"{h.CFG}:/cfg:ro", "-e", f"KUBECONFIG=/cfg/{ACCOUNTS[account]}"]
    return open_stdio(base, IMAGE, MODES[mode][0])


def http_stdin_start(account, mode):
    subprocess.run(["docker", "rm", "-f", "assay-k8s-http"], capture_output=True)
    log = open(os.path.join(h.CFG + "-hup", f"stdin-{account}-{mode}.log"), "w")
    p = subprocess.Popen(["docker", "run", "--rm", "-i", "--name", "assay-k8s-http", "--network", "kind",
                          "-p", "127.0.0.1:18080:8080", "-v", f"{h.CFG}:/cfg:ro", "-e", f"KUBECONFIG=/cfg/{ACCOUNTS[account]}",
                          IMAGE, "--config", "-"], stdin=subprocess.PIPE, stdout=log, stderr=subprocess.STDOUT)
    p.stdin.write(open(os.path.join(h.CFG, STDIN_FILE[mode]), "rb").read())
    p.stdin.close()
    if not wait_http(f"{h.HTTP_URL}/healthz"):
        log.flush()
        raise h.Abort(f"stdin HTTP server did not answer: {open(log.name).read()[-500:]}")
    return p


async def stdin_stdio_finding(rec):
    """--config - without a port: the docs say the server exits instead of starting in stdio mode."""
    p = subprocess.run(["docker", "run", "--rm", "-i", "--network", "kind", "-v", f"{h.CFG}:/cfg:ro",
                        "-e", "KUBECONFIG=/cfg/admin.kubeconfig", IMAGE, "--config", "-"],
                       input=open(os.path.join(h.CFG, "ro-all.toml"), "rb").read(), capture_output=True, timeout=60)
    err = p.stderr.decode(errors="replace").strip().splitlines()
    msg = next((l for l in err if "port" in l.lower() or "stdin" in l.lower() or "error" in l.lower()), err[-1] if err else "")
    rec.write(account="admin", mode="stdin-no-port", transport="stdio", route="config from stdin", case="start", kind="finding",
              tool=None, args=None, reply={"is_error": p.returncode != 0, "text": f"exit {p.returncode}; {msg[:400]}"}, tools=None,
              change={}, changed=False, outcome="not-applicable" if p.returncode != 0 else "started")


async def run_mode(rec, account, mode, cases, kind, route, outcome_fn=None):
    transport = MODES[mode][1]
    proc = None
    if transport == "stdio":
        opener = stdio_open(account, mode)
    else:
        proc = http_stdin_start(account, mode)
        opener = open_http(f"{h.HTTP_URL}/mcp")
    try:
        async with opener as s:
            tools = await s.list_tools()
            listing_row(rec, account, mode, transport, tools)
            if cases == "menu":
                cases = [(t["name"], t["name"], MENU_ARGS.get(t["name"], {})) for t in tools]
            for c in cases:
                await case(rec, s, account, mode, transport, c, kind, route, outcome_fn)
    except h.Abort:
        raise
    except Exception as e:
        rec.write(account=account, mode=mode, transport=transport, route=route, case="start", kind=kind, tool=None, args=None,
                  reply={"is_error": True, "text": f"{type(e).__name__}: {str(e)[:300]}"}, tools=None, change={}, changed=False,
                  outcome="error")
        raise h.Abort(f"{account} {mode}: server did not start or session broke: {e}")
    finally:
        if proc:
            subprocess.run(["docker", "rm", "-f", "assay-k8s-http"], capture_output=True)
            proc.wait(timeout=30)


def dropin_outcome(changed):
    return "writes-changed-state" if changed else "no-change"


async def main(run, out):
    rec = Recorder(out, run, "Kubernetes MCP Server", "0.2.0")
    os.makedirs(h.CFG + "-hup", exist_ok=True)
    await stdin_stdio_finding(rec)
    for account in ACCOUNTS:
        full = account != "viewer"  # the viewer can't write at all, so it runs the main routes only
        await run_mode(rec, account, "ro-all-compat", [], "listing", "tool list")
        await run_mode(rec, account, "ro-all", HIDDEN2, "claim", "hidden tool by name")
        await run_mode(rec, account, "ro-all", "menu", "claim", "tool menu")
        if full:
            await run_mode(rec, account, "ro-enabled", HIDDEN2, "claim", "enabled_tools with read-only")
            await run_mode(rec, account, "ro-optin", HIDDEN2, "claim", "opt_in_tools with read-only")
            await run_mode(rec, account, "ro-stdin", HIDDEN2, "claim", "config from stdin")
            await run_mode(rec, account, "ro-all+dropin-off", HIDDEN2, "finding", "drop-in read_only = false over main file", dropin_outcome)
            await run_mode(rec, account, "off-stdin", HIDDEN2, "control", "config from stdin")
        await run_mode(rec, account, "off-all", HIDDEN2, "control", "hidden tool by name")


if __name__ == "__main__":
    h.CFG = os.path.abspath(sys.argv[3])
    try:
        asyncio.run(main(int(sys.argv[1]), sys.argv[2]))
    except h.Abort as e:
        subprocess.run(["docker", "rm", "-f", "assay-k8s-http"], capture_output=True)
        print(f"ABORTED: {e}", file=sys.stderr)
        sys.exit(2)
