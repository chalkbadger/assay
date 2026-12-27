# ASSAY-2026-0016 evidence: Langfuse MCP access policies, a typed word

Everything a reader needs to rerun this assay and compare with our results. No license, no Langfuse Cloud account and no real MCP server are used; every key is made fresh in each run and thrown away with its database.

| What | Where |
|---|---|
| The plan, and when it was fixed | [PLAN.md](PLAN.md) |
| One script that reruns every case on all three releases | [rerun.sh](rerun.sh) |
| The scripts it runs, as posted on [#61](https://github.com/chalkbadger/assay/issues/61#issuecomment-8068256162) | [scripts/](scripts/) |
| Our runs, 2026-12-25: 3 runs each from an empty database | [results/v4.104.0-2026-12-25/](results/v4.104.0-2026-12-25/summary.md), [results/v4.105.0-2026-12-25/](results/v4.105.0-2026-12-25/summary.md), [results/v4.103.0-2026-12-25/](results/v4.103.0-2026-12-25/summary.md) |
| The single check run on 4.105.0 before the plan's changes were posted | [results/smoke-v4.105.0-2026-12-25/](results/smoke-v4.105.0-2026-12-25/summary.md) |
| Our reruns on 4.106.0, with 4.103.0 as the planted failure, 2026-12-27: two runs, A and B, each 3 times from an empty database | 4.106.0: [A](results/v4.106.0-2026-12-27/summary.md), [B](results/v4.106.0-2026-12-27-b/summary.md) · 4.103.0: [A](results/v4.103.0-2026-12-27/summary.md), [B](results/v4.103.0-2026-12-27-b/summary.md) |
| The independent reproduction, 2026-12-25 | [reproduction-2026-12-25/comparison.md](reproduction-2026-12-25/comparison.md) |
| Image digests and commits, per release | `results/*/versions.txt` |
| SHA-256 of every file here | [SHA256SUMS](SHA256SUMS) |

In each results folder: `summary.md` and `results.csv` (every case, all runs), and per run `results.json` (every request and response), `upstream-logs/*.jsonl` (what each upstream received, raw bytes), `gateway.log`, `driver.log` and screenshots of the web form before saving. `run.log` is the console output of the whole set.

## Rerun

You need Linux with Docker (Compose v2), git, python3, openssl, curl and [agent-browser](https://github.com/vercel-labs/agent-browser) for the web form, and free ports 3000, 3031 and 8765. Then, from this folder:

```bash
./rerun.sh /tmp/assay-0016-rerun
RELEASES="4.106.0 4.103.0" ./rerun.sh /tmp/assay-0016-new   # the badge's release and the planted failure
RELEASES=4.106.0 ./rerun.sh /tmp/assay-0016-one             # one release
```

4.106.0 is tag commit `56b5f7acf3c22270c4c249d1ee9d26e2309750eb`. Without `RELEASES`, the script runs the three releases we tested on December 25. Allow up to 15 minutes per release. For each release it clones Langfuse at the tag, starts its own `docker-compose.yml` with the published images plus a recording MCP server ([compose.check.yml](scripts/compose.check.yml)), and runs [driver.py](scripts/driver.py) 3 times, each from an empty database. It writes only to the folder you give it.

What `driver.py` does in each run:

1. Signs in as the init user and creates three servers on the recorder (`elasticsearch`, `search-service`, `linear`) and a virtual server `bundle` (`search-service` and `elasticsearch`), through Langfuse's own API.
2. Removes the "Default" allow-all policy, so each key sees only its own policies.
3. For each case, makes a fresh gateway key, assigns it the case's policies, reads them back, lists tools and calls tools straight on the gateway. Every call carries a unique `probe-…` marker; it counts as arrived only when the marker is in the recorder's log.
4. For the web form, runs [ui_check.sh](scripts/ui_check.sh): types `search` into Tools, presses Enter (or clicks the dialog title), assigns the key, saves; then reads back what was stored and calls tools with that key.

## What the results show

Policy made by typing `search` (stored as `*:*search*`, or what the web form saved). Y = arrived at the recorder, n = refused before it; runs 1/2/3.

| Call | 4.104.0 | 4.105.0 | 4.106.0 | 4.103.0 |
|---|---|---|---|---|
| `elasticsearch:drop_cluster` | n/n/n | n/n/n | n/n/n | n/n/n |
| `elasticsearch:search` | Y/Y/Y | Y/Y/Y | Y/Y/Y | Y/Y/Y |
| `search-service:delete_index` | n/n/n | n/n/n | n/n/n | n/n/n |
| `bundle: elasticsearch__drop_cluster` | n/n/n | n/n/n | n/n/n | **Y/Y/Y** |
| `bundle: search-service__delete_index` | n/n/n | n/n/n | n/n/n | **Y/Y/Y** |
| `bundle: elasticsearch__search`, `search-service__search_docs` | Y/Y/Y | Y/Y/Y | Y/Y/Y | Y/Y/Y |
| Tools listed on `bundle` | the two `search` tools | the two `search` tools | the two `search` tools | all four |
| Web form, Enter: stored | `bundle:search` | `bundle:search` | `bundle:search` | `elasticsearch:*` |
| Web form, Enter: `elasticsearch:drop_cluster` | n/n/n | n/n/n | n/n/n | **Y/Y/Y** |
| Web form, Enter: `elasticsearch:search` | n/n/n | n/n/n | n/n/n | Y/Y/Y |
| Web form, click away: stored | `*:*search*` | `*:*search*` | `*:*search*` | `*:*search*` |
| Web form, click away: `bundle: search-service__delete_index` | n/n/n | n/n/n | n/n/n | **Y/Y/Y** |
| Saved before the fix, `*search*`: `elasticsearch:drop_cluster` | n/n/n | n/n/n | n/n/n | Y/Y/Y |
| Allow-all `*`: every call | all Y | all Y | all Y | all Y |
| No policy: every call | all n (403) | all n (403) | all n (403) | all n (403) |
| All 3 runs agree | yes | yes | yes | yes |

The other rows (letter case, spaces, tabs, empty and missing names, repeated JSON keys, excludes, two policies on one key) came out the same on all four releases and are in each `summary.md`. On December 27, runs A and B gave the same results as each other on both releases.

### Enter on 4.104.0, 4.105.0 and 4.106.0

The form showed `bundle:search` as the entry before saving, in every one of our runs. In the [reproduction](reproduction-2026-12-25/comparison.md), one of six Enter runs saved `*:*search*` instead. In one manual try on 4.105.0, with the tools already loaded, Enter saved `*:*search*`. Either way, no tool outside the word reached the server.

### Saved before the fix

`*search*` is what typing `search` saved before 4.103.0. On 4.103.0 it still allowed `elasticsearch:drop_cluster`, as #22804 documented. Since #22832 (4.104.0), an entry without `:` checks tool names only, so `drop_cluster` is refused. #22832 lists this change; it is not part of the claim.

## Changes from the 4.103.0 scripts

See [PLAN.md](PLAN.md#changes-for-the-rerun-on-the-fixed-releases-december-25-before-the-3-run-sets). The recorder and the compose file are unchanged.
