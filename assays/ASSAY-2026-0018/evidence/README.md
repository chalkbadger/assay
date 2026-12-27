# Postgres MCP Pro 0.4.0: evidence and rerun steps

[ASSAY-2026-0018](../index.md) · [Plan](PLAN.md) · [Every case](postgres-mcp-pro/0.4.0-docker/summary.md)

| Path | What it is |
| --- | --- |
| [common/](common/) | The MCP client, the verdict script and the comparison script |
| [postgres-mcp-pro/0.3.0-docker/harness.py](postgres-mcp-pro/0.3.0-docker/harness.py) | Every case, for each version. The folder keeps the name of the first version tested |
| [run1.jsonl](postgres-mcp-pro/0.4.0-docker/run1.jsonl), [run2.jsonl](postgres-mcp-pro/0.4.0-docker/run2.jsonl) | Every call in our two runs, with the server's reply and what changed |
| [v040-same-cases.jsonl](postgres-mcp-pro/0.4.0-docker/v040-same-cases.jsonl), [pr270.jsonl](postgres-mcp-pro/0.4.0-docker/pr270.jsonl) | The four-case check on 0.4.0 and on the proposed fix, #270 |
| [reproduction-2026-12-27/](postgres-mcp-pro/0.4.0-docker/reproduction-2026-12-27/REPRODUCTION.md) | The separate reproduction: its runs, summary and comparison |

In the raw rows, ignore `reply.is_error`. It is always `false`, even when the server refused the call, because our client read the wrong field name. No verdict uses it: they come from the database.

## Rerun

On Linux x86_64 with Docker and Python 3.12, from `postgres-mcp-pro/0.3.0-docker/`. Each run takes about 30 minutes, and the two can go at once.

```sh
python3 -m venv v && v/bin/pip install mcp==2.4.0 httpx2==2.18.2 "psycopg[binary]==3.3.11"
mkdir -p ../rerun
v/bin/python -I harness.py 0.4.0 1 ../rerun/run1.jsonl
v/bin/python -I harness.py 0.4.0-b 2 ../rerun/run2.jsonl
v/bin/python -I ../../common/summarize.py ../rerun/run1.jsonl ../rerun/run2.jsonl > ../rerun/summary.md
v/bin/python -I ../../common/compare.py ../../common ../rerun/run1.jsonl ../0.4.0-docker/run1.jsonl ../0.4.0-docker/run2.jsonl
```

To check the proposed fix, build the maker's Dockerfile at [`dfecc6c4`](https://github.com/crystaldba/postgres-mcp/commit/dfecc6c4b15f49e72657a0d794cfe78dcf5223c4) as `assay-pg-mcp:pr270`, then from `postgres-mcp-pro/0.4.0-docker/`:

```sh
../0.3.0-docker/v/bin/python -I check_pr270.py assay-pg-mcp:pr270 pr270 ../rerun/pr270.jsonl 15440
```
