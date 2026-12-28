# GitHub MCP Server v2.4.2, read-only: evidence and rerun steps

[ASSAY-2026-0019](../index.md) · [Results](github-mcp-server/2.4.2/RESULTS.md) · [Plan](github-mcp-server/2.4.2/plan.md) · [Reproduction](github-mcp-server/2.4.2/reproduction-2026-12-28/REPRODUCTION.md)

| Path | What it is |
| --- | --- |
| [DEFINITION.md](DEFINITION.md) | What counts as a change, the rulings, and the routes every read-only assay runs |
| [common/](common/) | The MCP client (`mcp_drive.py`), the verdict script (`summarize.py`) and the comparison script (`compare.py`) shared by every read-only assay |
| [github-mcp-server/2.4.2/](github-mcp-server/2.4.2/) | Plan, stand-in GitHub, harness, both runs, their verdicts, and the independent reproduction |

To rerun, follow [the rerun steps](github-mcp-server/2.4.2/README.md#rerun-offline-on-a-disposable-linux-computer) from `github-mcp-server/2.4.2/`. Your results go to a new folder under `reruns/`; the last step compares them with ours case by case. A run takes about 1.5 hours on 4 CPUs.
