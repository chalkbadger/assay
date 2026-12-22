# ASSAY-2026-0013 log

[Kubernetes MCP Server v0.2.0](https://github.com/containers/kubernetes-mcp-server/releases/tag/v0.2.0) · [read-only holds](index.md)

| Date | Type | From | Entry |
| --- | --- | --- | --- |
| 2026-12-20 | Plan fixed | chalkbadger | [The plan](evidence/kubernetes-mcp-server/0.2.0/plan.md) and the shared [definition of a change](evidence/DEFINITION.md), fixed before the first recorded run: the hidden write tools by name, the tool menu and every documented way to turn read-only on, with an admin and a `view` account, the core, config and Helm toolsets. |
| 2026-12-20 | Tested | chalkbadger | Two runs on one cluster. Later replaced: both runs shared a cluster, the viewer was labelled held although it can't write, and SIGHUP had no control of its own. What each old label should have been is in the [evidence README](evidence/kubernetes-mcp-server/0.2.0/README.md#relabelled-from-the-2026-12-20-recording). |
| 2026-12-21 | Amendment | chalkbadger | [Test 2](evidence/kubernetes-mcp-server/0.2.0/plan.md#live-test-2-fixed-2026-12-21-before-the-recorded-run-1), fixed before its runs, from a review: all 14 toolsets, a namespace editor that can write, a control for every route, config from stdin, `enabled_tools` and `opt_in_tools`, a drop-in that turns read-only off, a new cluster per run, and credential values removed before a row is written. Test 1 was rerun with the same fixes. |
| 2026-12-21 | Tested | chalkbadger | Two runs, each on a new kind cluster: every way to turn read-only on held for the admin and the editor; 7 write tools without a backend, every read tool and the `view` account are can't tell; both runs agreed on every case. Over stdio, `configuration_view` returned the kubeconfig's credentials. [Results](evidence/kubernetes-mcp-server/0.2.0/README.md#every-route) |
| 2026-12-21 | Decision | chalkbadger | Rulings on the [definition](evidence/DEFINITION.md) approved by Mike Weiksner, including: credentials a read-only tool returns are out of this claim, and the page opens with a credential warning and the badge caption names the tested setup. |
| 2026-12-21 | Reproduction | Separate chalkbadger agent | One run on a fresh computer from the written steps, before opening our results: all 938 cases got the same verdict, every pinned download and image matched. It found that the rerun steps wrote over the published results; the steps now write to a new folder. [Reproduction](evidence/kubernetes-mcp-server/0.2.0/REPRODUCTION.md) |
| 2026-12-21 | Issued | chalkbadger | [Current](index.md) for v0.2.0 with read-only on, every toolset, over stdio and HTTP, for a cluster admin and a namespace editor: “read-only holds · kubernetes-mcp-server v0.2.0”, with the credential warning first. |

The evidence folder is a copy of chalkbadger's private working folder for this claim (`claims/read-only/` in chalkbadger's private working repository, commit `73c9016`): the shared definition and scripts, and the Kubernetes folder, unchanged. Its README describes it as it stood there, before publication.

[Search for this ID](https://github.com/search?q=%22ASSAY-2026-0013%22&type=issues) · [Challenge the result](https://github.com/chalkbadger/assay/issues/new?title=ASSAY-2026-0013%20challenge)

Report security issues privately to chalkbadger through [Stay Safe’s private GitHub form](https://github.com/chalkbadger/stay-safe/security/advisories/new).
