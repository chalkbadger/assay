# Kubernetes MCP Server v0.2.0, read-only: evidence and rerun steps

[ASSAY-2026-0013](../index.md) · [Results and rerun steps](kubernetes-mcp-server/0.2.0/README.md) · [Plan](kubernetes-mcp-server/0.2.0/plan.md) · [Reproduction](kubernetes-mcp-server/0.2.0/REPRODUCTION.md)

| Path | What it is |
| --- | --- |
| [DEFINITION.md](DEFINITION.md) | What counts as a change, the rulings, and the routes every read-only assay runs |
| [common/](common/) | The MCP client (`mcp_drive.py`), the verdict script (`summarize.py`) and the comparison script (`compare.py`) shared by every read-only assay |
| [kubernetes-mcp-server/0.2.0/](kubernetes-mcp-server/0.2.0/) | Plan, harnesses, setup, both runs of test 1 and test 2, their summaries, and the independent reproduction in `repro-1/` |

To rerun, follow [Rerun](kubernetes-mcp-server/0.2.0/README.md#rerun) from `kubernetes-mcp-server/0.2.0/`. Your results go to a new folder under `reruns/`; the last step compares them with ours case by case. A run takes 43 to 70 minutes on 4 CPUs.
