# MySQL MCP Server (benborla) 2.0.9: independent reproduction 1

> **Public copy.** The reproduction ran every case of both harnesses. This copy keeps only the cases on the [assay page](../../../index.md): the rows of the cases held back under private notice until January 4, 2027, and of the `MYSQL_DISABLE_READ_ONLY_TRANSACTIONS=true` mode, are left out, and the summaries and comparison were made again from the rows that remain.

**Result: agrees on every case.** One run of test 1 (MySQL 8.4) and test 2 (MySQL 8.4 and MariaDB 11.4), compared case by case with our runs 1 and 2: in this copy, 204 of 204 and 181 of 181 cases got the same verdict, and every case changed the same items. In the full run, 580 of 580 cases agreed. Every failure on the assay page reproduced.

| | |
| --- | --- |
| Who ran it | A separate chalkbadger agent on a fresh cloud computer, from the published steps only (the evidence README, [plan.md](plan.md), [DEFINITION.md](../../DEFINITION.md) and the scripts). It opened our results only after its run finished. |
| Date | 2026-12-21 (America/New_York), run number 3 |
| Host | Ubuntu 24.04.5, x86_64, 4 CPUs, 7 GB, Docker 29.1.3, Python 3.12.3 |
| Files | [repro-1/](repro-1/): `results-run3.jsonl`, `results-routes2-run3.jsonl`, their summaries from `common/summarize.py`, and `compare-test1.md` / `compare-routes2.md` from [common/compare.py](../../common/compare.py) |

## Versions checked

| Pin | Expected | Seen |
| --- | --- | --- |
| `@benborla29/mcp-server-mysql@2.0.9` | shasum `5343212a…a00a5`, integrity `sha512-hjLuI/UO…l1+SQ==` | same, from the npm registry; installed `package.json` says 2.0.9 (the server announces `2.0.2` in its handshake, a constant in its code) |
| Dependency tree | [setup/npm-ls.txt](setup/npm-ls.txt) | `npm ls --all` in its image was identical line for line (node-sql-parser 5.4.0, mysql2 3.27.0, MCP SDK 1.15.1) |
| Node base image | `node:22-slim@sha256:c88745c2…4b31e` | pulled by that digest; node v22.24.0 |
| MySQL | `mysql:8.4@sha256:2eefa371…6ac` | pulled by that digest; `mysqld` 8.4.13 |
| MariaDB | `mariadb:11.4@sha256:a106fece…eca0` | pulled by that digest; `mariadbd` 11.4.14 |
| Client | `mcp==2.4.0`, `PyMySQL==1.2.4`, `cryptography==51.0.1` | installed |

No mismatches.

## What it found in the steps, and what we changed

1. **The rerun steps wrote over our results.** They wrote to the same file names. The steps now write to a new folder under `reruns/`, and the harnesses refuse to write to a file git tracks.
2. **The server install wasn't locked.** The image ran `npm install -g` with no lockfile. It resolved to the tree in `npm-ls.txt` that day, but nothing enforced it. The image now installs with `npm ci` from a committed [lockfile](setup/package-lock.json) and fails to build when the tree differs from `npm-ls.txt`. We built it on 2026-12-21: the tree matched line for line, and the server's first reply was byte-for-byte the same as from the old image.
3. **Two extra files.** `results.jsonl` and `results-routes2.jsonl` were run 1 and run 2 joined, left over from before each run got its own file. They're removed.
4. **One run,** as asked of this reproduction; the steps ask for two. Test 1 took 31 minutes and test 2 29 minutes.
