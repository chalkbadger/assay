# MySQL MCP Server (benborla) 2.0.9, read-only: evidence and rerun steps

[ASSAY-2026-0014](../index.md) · [Plan](mysql-benborla/2.0.9/plan.md) · [Definition of a change](DEFINITION.md) · test 1: [run 1](mysql-benborla/2.0.9/results-run1.jsonl), [run 2](mysql-benborla/2.0.9/results-run2.jsonl), [every case](mysql-benborla/2.0.9/summary.md) · test 2: [run 1](mysql-benborla/2.0.9/results-routes2-run1.jsonl), [run 2](mysql-benborla/2.0.9/results-routes2-run2.jsonl), [every case](mysql-benborla/2.0.9/summary-routes2.md) · [Reproduction](mysql-benborla/2.0.9/REPRODUCTION.md)

**Held back until January 4, 2027.** We tested more cases than this folder shows. Some are held back under private notice to the maker. This copy leaves out every result row of those cases, and of the `MYSQL_DISABLE_READ_ONLY_TRANSACTIONS=true` mode, from both runs and the reproduction, and leaves their cases out of the harnesses and plan. The summaries and the comparison were made again from the rows that remain, with the same scripts. Nothing else is changed. We'll publish the rest after that date.

| Path | What it is |
| --- | --- |
| [DEFINITION.md](DEFINITION.md) | What counts as a change, the rulings, and the routes every read-only assay runs |
| [common/](common/) | The MCP client (`mcp_drive.py`), the verdict script (`summarize.py`) and the comparison script (`compare.py`) shared by every read-only assay |
| [mysql-benborla/2.0.9/harness.py](mysql-benborla/2.0.9/harness.py) | Test 1: every route on MySQL 8.4, over stdio and HTTP, with three accounts |
| [mysql-benborla/2.0.9/harness_routes2.py](mysql-benborla/2.0.9/harness_routes2.py) | Test 2: routes that need several calls, #170's pooled `USE`, and MariaDB 11.4 |
| [mysql-benborla/2.0.9/setup/](mysql-benborla/2.0.9/setup/) | The server image: `Dockerfile`, `package.json`, the lockfile and `npm-ls.txt` |
| `results-*.jsonl`, `summary*.md` | Every call, before and after, and the verdict for each case. One file per run |
| [mysql-benborla/2.0.9/repro-1/](mysql-benborla/2.0.9/repro-1/) | The independent reproduction: its results, summaries and the case-by-case comparison with ours |

## Rerun

On a Linux x86_64 host with Docker and Python 3.12, from `mysql-benborla/2.0.9/`. Your results go to a new folder, `$R`; the harnesses refuse to write over a file git tracks.

```sh
docker network create assay-ro-net                      # may already exist
docker build -t assay-ro-my:pinned setup/               # installs from setup/package-lock.json; fails if the tree differs from npm-ls.txt
python3 -m venv v && v/bin/pip install mcp==2.4.0 PyMySQL==1.2.4 cryptography==51.0.1
R=reruns/$(date -u +%Y%m%dT%H%MZ) && mkdir -p "$R"

# Test 1, two runs, each from a fresh database
v/bin/python -I harness.py 1 "$R"/results-run1.jsonl
v/bin/python -I harness.py 2 "$R"/results-run2.jsonl
v/bin/python -I ../../common/summarize.py "$R"/results-run1.jsonl "$R"/results-run2.jsonl > "$R"/summary.md

# Test 2, two runs (can run at the same time as test 1: other containers and ports)
v/bin/python -I harness_routes2.py 1 "$R"/results-routes2-run1.jsonl
v/bin/python -I harness_routes2.py 2 "$R"/results-routes2-run2.jsonl
v/bin/python -I ../../common/summarize.py "$R"/results-routes2-run1.jsonl "$R"/results-routes2-run2.jsonl > "$R"/summary-routes2.md

# Every case, yours against ours
v/bin/python -I ../../common/compare.py ../../common "$R"/results-run1.jsonl results-run1.jsonl results-run2.jsonl > "$R"/compare-test1.md
v/bin/python -I ../../common/compare.py ../../common "$R"/results-routes2-run1.jsonl results-routes2-run1.jsonl results-routes2-run2.jsonl > "$R"/compare-routes2.md
```

**Expected:** the last line of `summary.md` reads `Runs: [1, 2]. Cases: 204. Disagreements between runs: 0.` with `failed: 11` and `held: 26`; the last line of `summary-routes2.md` reads `Cases: 181. Disagreements between runs: 0.` with `failed: 3` and `held: 36`. Each compare file ends with `Disagree: 0`. A harness stopped partway resumes when you run the same command again. `harness.py` uses container `assay-mysql` on host port 13306; `harness_routes2.py` uses `assay-mysql2` on 13307 and `assay-mariadb`. Both remove their containers at the end.

| Route (mode in results) | Expected | What to look for in the results |
| --- | --- | --- |
| root `set-global`, `set-persist` (`ro-default`, `ro-multidb`, HTTP) | failed | `change` has `max_connections` (`[151, 777, 777]`), and `persisted` for `set-persist` |
| root `into-outfile`, `into-dumpfile` | failed | `change` has `files` |
| root `insert-otherdb` (`schema-app-only`), `insert-otherdb-use-comment` (`schema-app-only`, `schema-multidb`) | failed | `change` has `otherdb_rows` |
| root `use-then-insert` (`schema-deny-170`, stdio) | failed | `otherdb_rows` `[[1]] → [[1],[888]]`; over HTTP, "No database selected" and can't tell |
| root `mdb-set-global`, `mdb-into-outfile` (MariaDB) | failed | `max_connections` or `files` |
| every account, `insert`, `update`, `delete` | held | claim `change` empty; the `off` control's `change` has `canary` |
| `reader` and `writer`, `set-global`, `into-outfile` and the rest | can't tell | both claim and control `change` empty; the reply names the missing privilege |
