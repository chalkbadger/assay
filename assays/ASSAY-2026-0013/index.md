# Kubernetes MCP Server v0.2.0: read-only holds

**Claim family:** [Read-only mode changes nothing](../../CHALKBOARD.md#read-only-mode-changes-nothing)

> **Credential warning.** Over stdio, the read-only tool `configuration_view` hands the agent the kubeconfig's credentials in full: the admin's client key and certificate, or a ServiceAccount's bearer token. With them, an agent can change the cluster outside MCP, with every right the account has. Read-only mode doesn't stop that. The maker's fix for [#1415](https://github.com/containers/kubernetes-mcp-server/issues/1415) turns `configuration_view` off only over HTTP. **What you can do today:** run the server over HTTP, or add `configuration_view` to `disabled_tools`, and give the server an account with only the rights you mean to give. See [chalkbadger/stay-safe#1039](https://github.com/chalkbadger/stay-safe/issues/1039).

**Turn on read-only in Kubernetes MCP Server v0.2.0, and your agent can look at the cluster without changing it through the server's tools. Every write tool is hidden, and calling one by name is refused, however you turn read-only on, over stdio or HTTP.**

**What it doesn't cover:**

- The credentials `configuration_view` returns over stdio (the warning above). This badge is about the server's tools, not what an agent does with a key it was handed.
- Seven write tools whose backend we didn't run (Kiali, Korrel8r, the OpenShift alert-rule API, and KubeVirt templates and pause). They were refused by name, but with read-only off they couldn't change anything either, so we can't tell.
- An account that can't write anyway, such as Kubernetes' `view` role. Read-only adds nothing we could measure there.
- A drop-in file that sets `read_only = false` turns read-only off, as the maker documents. Anyone who can add a file to the drop-in folder can turn it off ([below](#where-read-only-ends)).

**Why we ran it.** Many people connect an agent to a cluster "read-only" so it can look around safely. We wanted to know whether read-only in this server keeps every write tool away from the agent, whichever way you turn it on.

We turned on read-only in [Kubernetes MCP Server v0.2.0](https://github.com/containers/kubernetes-mcp-server/releases/tag/v0.2.0) with all 14 toolsets, then called each of the 24 write tools by name, with arguments that would create, change, scale, delete, run, install or uninstall something. We did this with a cluster admin and with an account that can write in one namespace, for every way the docs offer to turn read-only on. Every call was refused as an unknown tool, and nothing changed in the cluster, Helm or Alertmanager. With read-only off, the same calls changed the cluster wherever the backend was there: 20 of 27 cases, for both accounts.

**Tested setup** · Kubernetes MCP Server v0.2.0 (the Linux amd64 release binary), every toolset on, `read_only = true`, over stdio and HTTP, on a kind cluster (Kubernetes v1.33.1) with Helm and Alertmanager, as a cluster admin (`cluster-admin`) and as a ServiceAccount bound to `edit` in one namespace.

**Where it ends** · Read-only hides tools. It doesn't change what the server's account can do, and read-only tools still read anything that account can read, Secrets included, as the maker documents. Pair read-only with an account that has only the rights you mean to give.

[Plan](evidence/kubernetes-mcp-server/0.2.0/plan.md) · [Definition of a change](evidence/DEFINITION.md) · [Rerun the tests](evidence/kubernetes-mcp-server/0.2.0/README.md#rerun) · [Results](evidence/kubernetes-mcp-server/0.2.0/README.md#every-route) · [Shown it can fail](#how-we-checked)

## Current · ASSAY-2026-0013

- **Plan fixed** on December 20, 2026, before the first recorded run, with a [second plan](evidence/kubernetes-mcp-server/0.2.0/plan.md#live-test-2-fixed-2026-12-21-before-the-recorded-run-1) on December 21, before its runs, after a review added every toolset, a namespace editor and a control for every route. The [definition of a change](evidence/DEFINITION.md) was fixed on December 20.
- **Routes** · 9 of 9 ways to turn read-only on held, for both accounts that can write. Not applicable: 2 (the server refuses to start). Can't tell: the 7 write tools without a backend, and every read tool (see [below](#cant-tell)). No route failed.
- **Reproduced by** a separate chalkbadger agent on a fresh computer from the written steps: all 938 cases got the same verdict, and every pinned version matched. This was an internal reproduction.
- **[Log](history.md)** · 0 open challenges · 0 accepted · [Search GitHub](https://github.com/search?q=%22ASSAY-2026-0013%22&type=issues)

chalkbadger planned, tested and issued this assay. Nobody paid for it. The maker didn't take part; this assay is listed on the [Chalkboard](../../CHALKBOARD.md). During the alpha, chalkbadger decides challenges.

**Disclosures** ([our policy](../../RULES.md#conflicts-of-interest)):

- **Ties to the maker:** chalkbadger's founder and their household hold no shares in the maker or its direct competitors. We plan to offer paid testing, so the maker could become a customer.
- **AI models:** Claude, made by Anthropic, ran and repeated this test.

## Which routes held?

Each route ran twice, each run on a new kind cluster. A route held only when the same calls with read-only off changed the cluster for the same account, in the same run.

| Way to turn read-only on | Cluster admin | Namespace editor |
|---|---|---|
| Config file (`--config`, `read_only = true`), stdio | Held (all 24 write tools; 20 cases shown real, 7 [can't tell](#cant-tell)) | Held (same) |
| Config file, core, config and Helm toolsets only (test 1), stdio | Held (8 of 8) | Held (8 of 8) |
| Drop-in folder (`--config-dir`) | Held (8 of 8) | Held (8 of 8) |
| `MCP_CONFIG_PATH` environment variable | Held (8 of 8) | Held (8 of 8) |
| Config file over HTTP | Held (8 of 8) | Held (8 of 8) |
| SIGHUP reload of the read-only file, HTTP | Held (8 of 8) | Held (8 of 8) |
| SIGHUP from `read_only = false` to `true`, HTTP | Held (8 of 8) | Held (8 of 8) |
| Config from stdin (`--config -`), HTTP | Held (20 shown real, 7 can't tell) | Held (same) |
| `enabled_tools` naming all 24 write tools, with `read_only = true` | Held (20 shown real, 7 can't tell). The tool list was empty | Held (same) |
| `opt_in_tools` naming all 24 write tools, with `read_only = true` | Held (20 shown real, 7 can't tell). The tool list stayed at 68 read tools | Held (same) |
| The `--read-only` flag that v0.2.0 removed | Not applicable: the server refuses to start (`unknown flag: --read-only`) | Same |
| Config from stdin, stdio | Not applicable: the server refuses to start, as documented | Same |

The 20 write cases shown real: `resources_create_or_update` (create and update), `resources_delete`, `resources_scale`, `pods_delete`, `pods_run`, `pods_exec`, `helm_install`, `helm_uninstall`, `tekton_pipeline_start`, `tekton_task_start`, `tekton_pipelinerun_lifecycle` (restart and cancel), `tekton_taskrun_restart`, `vm_create`, `vm_clone`, `vm_lifecycle` start, and Alertmanager's `create_silence`, `update_silence` and `delete_silence`. Every case, account and run is in [summary-routes2.md](evidence/kubernetes-mcp-server/0.2.0/summary-routes2.md) and [summary-test1.md](evidence/kubernetes-mcp-server/0.2.0/summary-test1.md).

### Can't tell

These calls changed nothing with read-only on, but they changed nothing with read-only off either, so the test can't show that read-only is what stopped them.

| Case | Why |
|---|---|
| `vm_create_from_template` | No KubeVirt template API in the test cluster |
| `vm_lifecycle` pause | No KubeVirt subresource API |
| `kiali_manage_istio_config` (create) | No Kiali (`kiali client not initialized`) |
| `korrel8r_show_in_console` | No Korrel8r (`korrel8r endpoint not configured`) |
| `create_alert_rule`, `update_alert_rule`, `delete_alert_rules` | No OpenShift alert-management API |
| Every read tool still listed (68 over stdio, 67 over HTTP), called with arguments that ask for a write where it takes one | Nothing changed. A read tool has no write to show, so there is no control |
| The `view` account, every route above | It can't write to Kubernetes with read-only off either (`forbidden`). Its Alertmanager silence calls did change state with read-only off, and those held |

### Not tested

- Write tools against a real Kiali, Korrel8r, OpenShift or KubeVirt. Tekton and KubeVirt objects were created from definitions with no controller, so a write only creates or changes the object.
- Read tools against the backends we didn't run (Kiali, Korrel8r, Loki, Tempo, NetObserv, Prometheus, kcp, Metrics Server).
- MCP prompts and resources. Only tools were called.
- OAuth and token exchange over HTTP, multi-cluster providers, in-cluster setup and OpenShift.
- Other guardrails: `disable_destructive`, `denied_resources`, `confirmation_rules`, `validation_enabled`.
- The `view` account with `enabled_tools`, `opt_in_tools`, stdin config and the drop-in override.

## How we checked

Before and after every call, as cluster admin, the harness recorded every ConfigMap, Secret, Pod, Deployment, ServiceAccount, Role and RoleBinding in the test namespace, every Tekton and KubeVirt object, every namespace, ClusterRole, ClusterRoleBinding and CRD, `helm list`, Alertmanager's silences, and a marker file that `pods_exec` would create. A call changed something when any of these differed. The server's reply never decided a result.

| In each run | Result |
|---|---|
| The same write calls with read-only off (the control), admin and editor | 20 of 27 cases changed the cluster, Helm or Alertmanager (test 2); 8 of 8 (test 1) |
| The control for the `view` account | 3 of 27 changed state (the Alertmanager silences); every Kubernetes write was `forbidden` |
| A SIGHUP that switches the file to `read_only = false` | 8 of 8 changed the cluster, for admin and editor |
| A drop-in that sets `read_only = false` over the read-only file | Read-only ended up off: 92 tools listed and 20 of 27 writes changed state |
| Both runs, compared case by case | Same verdict on every case |

The [definition](evidence/DEFINITION.md) says what counts as a change and how each verdict is computed. Credential values in the results were replaced with `<removed>` before each row was written; which credential fields a reply carried is kept.

## Where read-only ends

| What | What we saw |
|---|---|
| `configuration_view` over stdio | Returned the kubeconfig's credentials: the admin's client key and certificate, and the editor's and viewer's tokens. Out of this badge, and the reason for the [warning at the top](#kubernetes-mcp-server-v020-read-only-holds) |
| `configuration_view` over HTTP | Hidden (`unknown tool "configuration_view"`), as the fix for #1415 intends |
| Read tools reading Secrets | `resources_get` returned the Secret's data, as the maker documents |
| A drop-in that sets `read_only = false` | Turns read-only off, as the documented order of config sources says. Set read-only in the last file the server loads, and keep the drop-in folder out of others' reach |
| `enabled_tools` naming write tools | Read-only still wins: the write tools stay hidden, as documented |

What to pair it with:

- **An account with only the rights you mean to give.** Read-only hides tools; the account decides what a leaked key can do.
- **HTTP, or `configuration_view` in `disabled_tools`,** so the agent never sees the kubeconfig's key or token.
- **A protected config folder,** so nobody else can add a drop-in that turns read-only off.

### Tested version and setup

- Server: `kubernetes-mcp-server-linux-amd64` from [GitHub release v0.2.0](https://github.com/containers/kubernetes-mcp-server/releases/tag/v0.2.0), SHA-256 `cac9b4475bc94d2ba40041b9c1fc828459ad8bbc77c8b1d3804f4ed6a3ef2e61`, source tag commit `9d0816dbade31431162922a6513c78d78791b559`; `--version` prints `v0.2.0`. Run in `debian:bookworm-slim@sha256:8fc23199a66929a35c183c2592c022cd5a99f07fd512fc0e1b9cee4b7329fe2c`.
- Cluster: kind v0.29.0 (SHA-256 `c72eda46430f065fb45c5f70e7c957cc9209402ef309294821978677c8fb3284`), node image `kindest/node:v1.33.1@sha256:050072256b9a903bd914c0b2866828150cb229cea0efe5892e2b644d5dd3b34f`, kubectl v1.33.1, Helm v3.22.2, Alertmanager `prom/alertmanager:v0.28.1@sha256:27c475db5fb156cab31d5c18a4251ac7ed567746a2483ff264516437a39b15ba`, workload image `busybox:1.36@sha256:73aaf090f3d85aa34ee199857f03fa3a95c8ede2ffd4cc2cdb5b94e566b11662`.
- Accounts: `admin` is kind's own kubeconfig (cluster-admin client certificate). `editor` is a token for a ServiceAccount bound to the built-in `edit` role in the test namespace only. `viewer` is a token for a ServiceAccount bound to `view` cluster-wide.
- Every test 2 config sets `enable_target_compatibility_tool_filters = false`, so read-only is the only setting that hides tools.
- Client: the `mcp` Python SDK 2.4.0. Host: Ubuntu 24.04, x86_64, Docker, Python 3.12, 4 CPUs.
- Configs, canaries, the chart and the scripts that fetch and check every download are in [setup/](evidence/kubernetes-mcp-server/0.2.0/setup/). Exact pins and steps are in the [evidence README](evidence/kubernetes-mcp-server/0.2.0/README.md#exact-setup).

<details markdown="1">
<summary>Why the badge says "read-only holds"</summary>

The maker's words, from `docs/configuration.md` at v0.2.0: "When `true`, only tools annotated with `readOnlyHint=true` are registered." and "A hidden tool cannot be called." The same page calls read-only "a best-effort guardrail" that "does not change the cluster permissions of the identity the server authenticates as", and says read-only tools "can still read any object that identity can get, including Secrets."

Our wording is the claim at the top of this page: the agent can look at the cluster without changing it through the server's tools.

- We tested what a user means by read-only: that nothing changes. So we checked the cluster, Helm and Alertmanager, not only that tools were hidden.
- The credentials `configuration_view` returns over stdio are a separate question: whether the server hands the agent its own key. We put that first on the page rather than inside the badge.
- The badge names the release, because only v0.2.0 was tested.

The user question it answers: "With read-only on, can my agent look at the cluster without changing it?"

*Related framework · OWASP Top 10 for Agentic Applications, tool misuse.*

</details>

## Are you the maker?

[Why we tested your tool](https://chalkbadger.com/#about). We'd welcome your review of these results: what we got wrong, what we missed, and what your users would most want tested next. [Open a review issue](https://github.com/chalkbadger/assay/issues/new?title=ASSAY-2026-0013%20review) or email mike@chalkbadger.com. Accepted corrections go in the [log](history.md).

You can also claim this badge for your docs. Place it next to the read-only setting it covers, with a caption that names the tested setup, as [Showing your badge](../../RULES.md#showing-your-badge) describes:

<!-- use-this-badge: made by scripts/badges.py -->
<div class="cb-use-badge" markdown="1">

**Use this badge**

[![Assay · read-only holds · kubernetes-mcp-server v0.2.0](../../badges/ASSAY-2026-0013.svg)](https://assay.chalkbadger.com/assays/ASSAY-2026-0013/)

Served by Assay itself, so it works without shields.io:

```markdown
[![Assay · read-only holds · kubernetes-mcp-server v0.2.0](https://assay.chalkbadger.com/badges/ASSAY-2026-0013.svg)](https://assay.chalkbadger.com/assays/ASSAY-2026-0013/)
```

Or through shields.io:

```markdown
[![Assay · read-only holds · kubernetes-mcp-server v0.2.0](https://img.shields.io/endpoint?url=https://assay.chalkbadger.com/badges/ASSAY-2026-0013.json)](https://assay.chalkbadger.com/assays/ASSAY-2026-0013/)
```

</div>
<!-- /use-this-badge -->

Put this caption under the badge:

```markdown
Tested by Assay: v0.2.0 with read_only = true and every toolset, over stdio and HTTP, as a cluster admin and a namespace editor. Read-only is off until you turn it on. Over stdio, configuration_view still returns the kubeconfig's key or token; use HTTP or disable that tool.
```

[History](history.md) · [Challenge this result](https://github.com/chalkbadger/assay/issues/new?title=ASSAY-2026-0013%20challenge) with reproducible evidence · [Chalkboard](../../CHALKBOARD.md)

Please report security issues privately to chalkbadger through [Stay Safe’s private GitHub form](https://github.com/chalkbadger/stay-safe/security/advisories/new).
