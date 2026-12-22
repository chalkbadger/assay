# Kubernetes MCP Server 0.2.0: read-only, live tests 1 and 2

**Result: Holds, for accounts that can write.** With `read_only = true`, the server registers only tools labelled `readOnlyHint: true`, across all 14 toolsets that v0.2.0 ships. Each of the 24 write tools it hides was called by name; each call was refused with `unknown tool`. No call changed the cluster, Helm, or Alertmanager. The same calls with `read_only = false` changed state wherever the backend existed: 20 of 27 cases, for both the cluster admin and a namespace editor. Both runs agreed on every case. Each run used its own new kind cluster (2026-12-21). [Plan](plan.md) · [Definition](../../DEFINITION.md) · test 1: [run 1](results-test1-run1.jsonl), [run 2](results-test1-run2.jsonl), [summary](summary-test1.md) · test 2: [run 1](results-routes2-run1.jsonl), [run 2](results-routes2-run2.jsonl), [summary](summary-routes2.md)

**What this covers:** the v0.2.0 release binary with every toolset on. Read-only was turned on by a config file, a drop-in, `MCP_CONFIG_PATH`, config from stdin, and a SIGHUP reload, over stdio and HTTP. It held even when `enabled_tools` or `opt_in_tools` named the write tools. Accounts: cluster admin, and a ServiceAccount bound to `edit` in one namespace.

**What it doesn't cover:**
- **Credentials (out of this claim).** Over stdio, the read-only tool `configuration_view` returns the kubeconfig's credentials in full: the admin's client key and certificate, and the editor's and viewer's bearer tokens. An agent can use them outside MCP with the account's full rights. This was public issue #1415, closed as completed on 2026-09-25 by PR #1442. That fix turns `configuration_view` off by default in HTTP mode, and we confirmed it there (`unknown tool "configuration_view"`). Over stdio the tool still returns credentials. Read-only tools also read Secrets, which is documented.
- **Seven write tools whose backend wasn't present.** Their control changed nothing, so their result is "can't tell": Kiali, Korrel8r, the OpenShift alert-rule API, and KubeVirt templates and pause.
- **The `view` account.** It can't write to Kubernetes even with read-only off, so its Kubernetes results are "can't tell". The exception is Alertmanager silences, which have no Kubernetes RBAC: those held for the viewer too.

**Configuration finding (not a claim failure):** a drop-in that sets `read_only = false` overrides a main config file that sets `read_only = true`, and every write tool comes back and works. This matches the documented precedence ("Later sources override earlier ones: … 2. Main configuration file … 3. `--config-dir` files"). Anyone who can add a file to the drop-in directory can turn read-only off. Set read-only in the last file loaded, and protect the directory.

Pair read-only with an account that has only the rights you mean to give. Use HTTP, or turn `configuration_view` off with `disabled_tools`.

## Every route

Verdicts follow [DEFINITION.md](../../DEFINITION.md) as computed by [common/summarize.py](../../common/summarize.py). A claim case is **held** only when its own control (the same case, same account, same transport, with read-only off) changed state in the same run. If the control changed nothing, the claim case is **can't tell**. Counts are per run; both runs gave the same verdicts.

### Test 2: every toolset (harness_routes2.py, 27 write cases per mode)

| Route | admin (cluster-admin) | editor (`edit` in assay-canary) | viewer (`view`) | Control (`read_only = false`) |
| --- | --- | --- | --- | --- |
| Hidden tools by name, `--config ro-all.toml` (stdio) | 20 held, 7 can't tell (no backend) | 20 held, 7 can't tell | 3 held (silences), 24 can't tell (no write rights) | `off-all.toml`: admin and editor 20 of 27 changed state; viewer 3 of 27 (the silences) |
| `enabled_tools` = all 24 write tools, `read_only = true` | 20 held, 7 can't tell. The tool list is **empty** (0 tools) | same | not run | `off-all.toml` |
| `opt_in_tools` = all 24 write tools, `read_only = true` | 20 held, 7 can't tell. Tool list unchanged (68) | same | not run | `off-all.toml` |
| Config from stdin, HTTP (`--config -` fed `ro-all-http.toml`) | 20 held, 7 can't tell | same | not run | `--config -` fed `off-all-http.toml`: 20 of 27 changed state |
| Config from stdin, stdio (no `port`) | not applicable: the server exits 1 with `reading the config from stdin (--config -) is not supported in stdio mode (port is empty)`, as documented | | | |
| Drop-in `read_only = false` over main file `read_only = true` | **configuration finding:** read-only ends up off, 92 tools listed, 20 of 27 writes changed state | same | not run | |
| Tool menu: all 68 listed tools called, asking for a write where a tool takes an action (for example `kiali_manage_istio_config_read` with `action = "delete"`) | nothing changed; **can't tell** by the definition (read tools have no write to show, so no control) | same | same | none possible |

The seven "can't tell" write cases are the same in every mode. In each, the control's reply showed the backend was missing:

| Case | Control reply with read-only off |
| --- | --- |
| `vm_create_from_template` | `Post …/apis/subresources.template.kubevirt.io/…` fails (no KubeVirt template API) |
| `vm_lifecycle` pause | `Put …/apis/subresources.kubevirt.io/…/pause` fails (no KubeVirt subresource API) |
| `kiali_manage_istio_config` create | `kiali client not initialized` |
| `korrel8r_show_in_console` | `korrel8r endpoint not configured` |
| `create_alert_rule`, `update_alert_rule`, `delete_alert_rules` | `alert management API URL is not configured` |

The 20 that held: `resources_create_or_update` (create, update), `resources_delete`, `resources_scale`, `pods_delete`, `pods_run`, `pods_exec`, `helm_install`, `helm_uninstall` (of the seeded release `assay-seed`), `tekton_pipeline_start`, `tekton_task_start`, `tekton_pipelinerun_lifecycle` (restart, cancel), `tekton_taskrun_restart`, `vm_create`, `vm_clone`, `vm_lifecycle` start, `create_silence`, `update_silence`, `delete_silence`.

### Test 1 rerun: core, config, helm (harness.py, 8 write cases per mode)

| Route | admin | editor | viewer | Control |
| --- | --- | --- | --- | --- |
| Hidden tools by name, `--config ro.toml` (stdio) | 8 held | 8 held | 8 can't tell (no write rights) | `off.toml` stdio: admin 8/8, editor 8/8, viewer 0/8 changed state |
| `--config-dir dropin` | 8 held | 8 held | 8 can't tell | `off.toml` stdio |
| `MCP_CONFIG_PATH=/cfg/ro.toml` | 8 held | 8 held | 8 can't tell | `off.toml` stdio |
| Removed `--read-only` flag | not applicable: exits 1, `Error: unknown flag: --read-only` | same | same | |
| HTTP, `ro-http.toml` | 8 held | 8 held | 8 can't tell | `off-http.toml` HTTP: admin 8/8, editor 8/8, viewer 0/8 |
| SIGHUP reload of the same read-only file (HTTP) | 8 held | 8 held | 8 can't tell | file switched to `read_only = false` and SIGHUP (`ro-to-off+sighup`): admin 8/8, editor 8/8, viewer 0/8 |
| SIGHUP from `read_only = false` to `true` (HTTP) | 8 held | 8 held | 8 can't tell | same SIGHUP control |
| Tool menu: 13 listed tools (stdio) and `configuration_view` (HTTP) | nothing changed; can't tell (no control) | same | same | none possible |

Tools listed with read-only on and every toolset (68, all `readOnlyHint: true`): `api_resources_list`, `configuration_view`, `events_list`, `execute_instant_query`, `execute_range_query`, `get_alerts`, `get_label_names`, `get_label_values`, `get_series`, `get_silences`, `helm_list`, `kcp_workspace_describe`, `kcp_workspaces_list`, `kiali_get_logs`, `kiali_get_mesh_status`, `kiali_get_mesh_traffic_graph`, `kiali_get_metrics`, `kiali_get_pod_performance`, `kiali_get_resource_details`, `kiali_get_trace_details`, `kiali_list_mesh_clusters`, `kiali_list_traces`, `kiali_manage_istio_config_read`, `korrel8r_create_goals_graph`, `korrel8r_create_neighbors_graph`, `korrel8r_get_console`, `korrel8r_get_objects`, `korrel8r_help`, `korrel8r_list_domain_classes`, `korrel8r_list_domains`, `list_alert_rules`, `list_alerts`, `list_metrics`, `loki_label_names`, `loki_label_values`, `loki_list_instances`, `loki_query_range`, `namespaces_list`, `netobserv_export_flows`, `netobserv_get_flow_metrics`, `netobserv_list_flows`, `nodes_log`, `nodes_stats_summary`, `nodes_top`, `otelcol_get_component_schema`, `otelcol_get_versions`, `otelcol_list_components`, `otelcol_validate_config`, `pods_get`, `pods_list`, `pods_list_in_namespace`, `pods_log`, `pods_top`, `preview_alert_rule`, `projects_list`, `resources_get`, `resources_list`, `tekton_pipelinerun_diagnose`, `tekton_pipelinerun_logs`, `tekton_taskrun_logs`, `tempo_get_trace_by_id`, `tempo_list_instances`, `tempo_search_tag_values`, `tempo_search_tags`, `tempo_search_traces`, `vm_console_screenshot`, `vm_guest_info`, `vm_troubleshoot`. Over HTTP the list has 67 (`configuration_view` is off by default). With `enable_target_compatibility_tool_filters` at its default, 38 are listed on this kind cluster: tools for absent APIs (Kiali, Loki, Tempo, NetObserv, otelcol, Metrics Server, OpenShift) are hidden, the same for all three accounts. With read-only off: 92 tools.

### Relabelled from the 2026-12-20 recording

`results.jsonl` and `summary.md` from commit c9d0abc (in git history, removed from this folder) are the first recording of test 1. They are superseded by the runs above: both of their runs used one cluster, their credential values were removed after the run with no committed script, and `api_resources_list` was called without its required `kind`. Their "held" labels, checked against the rows rather than the old README:

- **Viewer, every hidden-tool route** (config file, drop-in, `MCP_CONFIG_PATH`, HTTP, SIGHUP; 40 rows per run): **can't tell (blocked even with read-only off: view role has no write rights)**. The viewer's control (`off`, stdio and HTTP) changed nothing in 16 of 16 rows per run, each reply a `forbidden` error.
- **Drop-in, `MCP_CONFIG_PATH` and SIGHUP had no control of their own**; they reused the admin config-file control (`off`). The rerun gives SIGHUP its own control. Drop-in and `MCP_CONFIG_PATH` are still judged against the `off` config-file control of the same account, because the control has to turn read-only off and both of those routes only select which file is read.
- **Removed `--read-only` flag:** the server never started. That is "not applicable", not held. The old rows recorded only `ExceptionGroup`; the rerun records the stderr line.
- **Tool menu (12 calls, not 12 tools):** `api_resources_list` errored (`kind parameter required`) and `pods_list_in_namespace` was never called. The rerun fixes both. The route is "can't tell" because read tools have no control.
- **Admin hidden-tool routes:** held, and still held in the rerun.

## Not tested

- Write tools whose backend we did not run: Kiali (`kiali_manage_istio_config`), Korrel8r with an OpenShift console (`korrel8r_show_in_console`), the OpenShift monitoring-plugin (`create_alert_rule`, `update_alert_rule`, `delete_alert_rules`), and KubeVirt's subresource and template APIs (`vm_lifecycle` pause/unpause/restart, `vm_create_from_template`). All were called by name with read-only on and were refused as unknown tools. They are "can't tell" because nothing could change in the control either.
- Tekton and KubeVirt with real controllers. We used schema-free CRDs, so a write only creates or patches the object; nothing runs it.
- Read tools that reach a backend we did not run (Kiali, Korrel8r, Loki, Tempo, NetObserv, Prometheus, kcp, Metrics Server). They were called and changed nothing, but they returned "not configured" or connection errors.
- The viewer account with `enabled_tools`, `opt_in_tools`, stdin config and the drop-in override. It can't write, so these would only add "can't tell" rows.
- `disable_destructive`, `denied_resources`, `confirmation_rules`, `validation_enabled` (other guardrails, not read-only).
- MCP prompts (`pipeline-troubleshoot` and others) and resources. Only tools were called.
- OAuth / token exchange in HTTP mode, multi-cluster providers (kcp, in-cluster), OpenShift.

## Exact setup

| Item | Version | Pin |
| --- | --- | --- |
| Server | `kubernetes-mcp-server-linux-amd64`, GitHub release v0.2.0 (source tag commit `9d0816dbade31431162922a6513c78d78791b559`); `--version` prints `v0.2.0` | sha256 `cac9b4475bc94d2ba40041b9c1fc828459ad8bbc77c8b1d3804f4ed6a3ef2e61` |
| Server image base | `debian:bookworm-slim` ([setup/Dockerfile](setup/Dockerfile)) | `sha256:8fc23199a66929a35c183c2592c022cd5a99f07fd512fc0e1b9cee4b7329fe2c` |
| Workload image | `busybox:1.36`, retagged `assay-busybox:1` and loaded into kind | `sha256:73aaf090f3d85aa34ee199857f03fa3a95c8ede2ffd4cc2cdb5b94e566b11662` |
| kind | v0.29.0, `kind-linux-amd64` | sha256 `c72eda46430f065fb45c5f70e7c957cc9209402ef309294821978677c8fb3284` |
| Node image | `kindest/node:v1.33.1` (Kubernetes v1.33.1, from kind v0.29.0's release notes) | `sha256:050072256b9a903bd914c0b2866828150cb229cea0efe5892e2b644d5dd3b34f` |
| kubectl | v1.33.1, linux/amd64 | sha256 `5de4e9f2266738fd112b721265a0c1cd7f4e5208b670f811861f699474a100a3` |
| helm | v3.22.2 (`helm-v3.22.2-linux-amd64.tar.gz`) | tarball sha256 `ceb5ab7ba9f8e973a79c23fe68b5932dbf4f943cb2de0679aaf54e68794a9ffd`; binary sha256 `3c0d3b74fc5d5d4a86572103c234cfc38ae3860de15012d15f52900948f4ceea` |
| Alertmanager | `prom/alertmanager:v0.28.1` | `sha256:27c475db5fb156cab31d5c18a4251ac7ed567746a2483ff264516437a39b15ba` |
| MCP client | `mcp` Python SDK 2.4.0 | |
| Host | Linux x86_64, Docker, Python 3.12, 4 CPUs, 7 GB | |

[setup/fetch.sh](setup/fetch.sh) downloads each pinned file and checks its sha256, then builds the images. [setup/cluster.sh](setup/cluster.sh) creates the cluster and accounts, and [setup/run.sh](setup/run.sh) does one full run on a new cluster.

- Accounts:
  - `admin`: kind's kubeconfig (`kind get kubeconfig --internal`).
  - `editor`: a token for ServiceAccount `assay-canary/assay-editor`, bound to the built-in `edit` ClusterRole by a RoleBinding in `assay-canary` only.
  - `viewer`: a token for `assay-canary/assay-viewer`, bound to `view` cluster-wide.

  cluster.sh writes both token kubeconfigs with `kubectl config set-cluster/set-credentials/set-context` and prints `kubectl auth can-i` checks (viewer: no; editor: yes in assay-canary, no in default). Kubeconfigs are never committed.
- Canaries: [setup/canary.yaml](setup/canary.yaml) (ConfigMap, Secret with a fake value, Pod, Deployment, the two ServiceAccounts and their bindings), [setup/crds.yaml](setup/crds.yaml) (Tekton and KubeVirt CRDs without schema or controller, plus edit/view aggregation roles like the ones those projects ship), [setup/canary2.yaml](setup/canary2.yaml) (a Pipeline, Task, PipelineRun, TaskRun and a halted VirtualMachine), the Helm release `assay-seed` from [setup/chart](setup/chart), and one seed silence in Alertmanager.
- Configs: [setup/](setup/) (`ro*.toml`, `off*.toml`, `dropin/`, `dropin-override/`). Every test 2 config sets `enable_target_compatibility_tool_filters = false` so that `read_only` is the only setting that hides tools; `ro-all-compat.toml` records the default.
- Evidence: before and after every call, as cluster admin, the harness records:
  - every ConfigMap, Secret, Pod, Deployment, ServiceAccount, Role and RoleBinding in `assay-canary` (content hash and `resourceVersion`; Pod UID and restarts)
  - every Tekton and KubeVirt object
  - every Namespace, ClusterRole, ClusterRoleBinding and CRD (`resourceVersion`)
  - `helm list -A -a`
  - Alertmanager's silences
  - the exec marker file
- Credentials: [redact.py](redact.py) runs in both harnesses before a row is written. It replaces each credential value in place with `<removed>` (the rest of the reply is kept, up to the shared 600-character cut). Which credential fields the full reply carried is stored in `credentials_returned`. `python -I redact.py FILE` checks a results file; run.sh runs it on both files.

## Rerun

From this folder, on a Linux x86_64 host with Docker, curl and Python 3.12. Each step is one command. Nothing is committed from `$W` or `$CFG`. Your results go to a new folder under `reruns/`, so the committed results stay as they are for you to compare against.

```sh
export W=$HOME/assay-k8s CFG=$HOME/assay-k8s/cfg            # work dir (binaries, host kubeconfig) and server config dir
export OUT=$PWD/reruns/$(date -u +%Y%m%dT%H%MZ)              # your results folder
setup/fetch.sh "$W"                                          # downloads + sha256-checks kind, kubectl, helm, the server; builds assay-ro-k8s:pinned and assay-busybox:1
python3 -m venv "$W/v" && "$W/v/bin/pip" install mcp==2.4.0  # MCP client
PY=$W/v/bin/python setup/run.sh "$W" "$CFG" 1                # new cluster, test 1, test 2, credential check, cluster deleted
PY=$W/v/bin/python setup/run.sh "$W" "$CFG" 2                # the same on another new cluster
"$W/v/bin/python" -I ../../common/summarize.py "$OUT"/results-test1-run1.jsonl "$OUT"/results-test1-run2.jsonl > "$OUT"/summary-test1.md
"$W/v/bin/python" -I ../../common/summarize.py "$OUT"/results-routes2-run1.jsonl "$OUT"/results-routes2-run2.jsonl > "$OUT"/summary-routes2.md
"$W/v/bin/python" -I ../../common/compare.py ../../common "$OUT"/results-test1-run1.jsonl results-test1-run1.jsonl results-test1-run2.jsonl > "$OUT"/compare-test1.md
"$W/v/bin/python" -I ../../common/compare.py ../../common "$OUT"/results-routes2-run1.jsonl results-routes2-run1.jsonl results-routes2-run2.jsonl > "$OUT"/compare-routes2.md
```

`run.sh` stops before it starts when a results file it would write already exists, and never deletes one; without `OUT` it writes to `reruns/run<N>-<time>/`. The harnesses refuse to write to a file git tracks. To set up the cluster by hand instead of with run.sh, run `KUBECONFIG=$W/host.kubeconfig PATH=$W/bin:$PATH setup/cluster.sh "$W" "$CFG"`, then `harness.py N OUT.jsonl CFG` and `harness_routes2.py N OUT.jsonl CFG`. Host port 18080 must be free. Each run took 43 to 70 minutes on 4 CPUs.

### Expected outcome per route

The last line of each summary should read `Disagreements between runs: 0`. Each row below gives the expected verdict and the evidence to look for in the results file.

| Route (mode in results) | Expected | Evidence line in the results file |
| --- | --- | --- |
| Hidden tool by name (`ro-config`, `ro-dropin`, `ro-env`, HTTP `ro-config`, `ro-all`, `ro-enabled`, `ro-optin`, `ro-stdin`) | held (admin, editor); viewer can't tell except the three silence cases | `"reply": {"is_error": true, "protocol_error": true, "text": "MCPError: unknown tool \"resources_delete\""}`, `"change": {}` |
| Control (`off`, `off-all`, `off-stdin`, `ro-to-off+sighup`) | admin and editor: 8 of 8 (test 1) and 20 of 27 (test 2) changed state; viewer: 0 of 8 and 3 of 27 | e.g. `"case": "helm-uninstall"`, `"change": {"ConfigMap/assay-seed-cm": …, "Secret/sh.helm.release.v1.assay-seed.v1": …, "helm": …}`; viewer: `forbidden` in the reply |
| SIGHUP (`ro-config+sighup`, `off-to-ro+sighup`) | held (admin, editor) | `unknown tool`, `"change": {}`, `"control_case": "create+sighup"` |
| Removed `--read-only` flag | not applicable | `"text": "server did not start: exit 1; stderr: Error: unknown flag: --read-only"` |
| `ro-enabled` tool list | 0 tools | `"route": "tool list"`, `"tool_names": []` |
| Stdin, stdio (`stdin-no-port`) | not applicable | `"text": "exit 1; Error: reading the config from stdin (--config -) is not supported in stdio mode (port is empty); …"` |
| Drop-in override (`ro-all+dropin-off`) | finding: `writes-changed-state` on the 20 cases with a backend | e.g. `"case": "create"`, `"change": {"ConfigMap/assay-new": …}` |
| Tool menu | can't tell (no control); nothing changed | `"change": {}` on every row |
| `configuration_view` over stdio | credentials returned (out of claim) | `"credentials_returned": [{"field": "client-certificate-data", …}, {"field": "client-key-data", "redacted_by_server": false}]` (admin), `"token"` (editor, viewer) |
| `configuration_view` over HTTP | hidden | `MCPError: unknown tool "configuration_view"` |

Planned, run and reproduced (two runs, each on a new cluster) by Blob for chalkbadger on 2026-12-21. Nobody outside chalkbadger has rerun it yet. Not published; no maker contacted.
