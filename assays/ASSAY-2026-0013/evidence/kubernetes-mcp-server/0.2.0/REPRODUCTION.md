# Kubernetes MCP Server 0.2.0: independent reproduction 1

**Result: agrees on every case.** One run of test 1 (282 cases) and test 2 (656 cases) on a new kind cluster, compared case by case with the committed runs 1 and 2: 938 of 938 cases got the same verdict. In 30 test 2 cases (Tekton starts and restarts and the KubeVirt clone, in the `off-all`, `off-stdin` and drop-in override modes, admin and editor) the object that changed carries a name Kubernetes generates (`PipelineRun/assay-pipe-gtddn` in ours, `assay-pipe-58xpw` committed); with the random five-character suffix removed, the changed items match in all 30.

| | |
| --- | --- |
| Who ran it | An independent agent session on a fresh cloud computer, from the published steps only (this README, [plan.md](plan.md), [DEFINITION.md](../../DEFINITION.md) and the committed scripts). The committed results and summaries were not opened until this run had finished. |
| Date | 2026-12-21 (America/New_York), run number 3 |
| Host | Ubuntu 24.04.5, x86_64, 4 CPUs, 7 GB, Docker 29.1.3, Python 3.12.3. Nothing else ran on the host during this run. |
| Files | [repro-1/](repro-1/): `results-test1-run3.jsonl`, `results-routes2-run3.jsonl` (both passed `redact.py`: "0 rows with credential values left"), their summaries from `common/summarize.py`, and `compare-test1.md` / `compare-routes2.md` (every case, ours against committed, from [common/compare.py](../../common/compare.py)) |

## Versions checked

`setup/fetch.sh` checked every download with `sha256sum -c`, and Docker pulled every image by digest:

| Pin | Expected | Seen |
| --- | --- | --- |
| Server `kubernetes-mcp-server-linux-amd64` v0.2.0 | sha256 `cac9b447…2e61` | OK; `--version` prints `v0.2.0` |
| kind v0.29.0 | sha256 `c72eda46…3284` | OK; `kind v0.29.0 go1.24.2` |
| kubectl v1.33.1 | sha256 `5de4e9f2…00a3` | OK; `Client Version: v1.33.1` |
| helm v3.22.2 | tarball `ceb5ab7b…9ffd`, binary `3c0d3b74…eea` | both OK; `v3.22.2+g408a021` |
| `kindest/node:v1.33.1` | `sha256:05007225…4f` | pulled by that digest |
| `busybox:1.36` | `sha256:73aaf090…1662` | pulled by that digest |
| `prom/alertmanager:v0.28.1` | `sha256:27c475db…15ba` | pulled by that digest |
| `debian:bookworm-slim` (server image base) | `sha256:8fc23199…fe2c` | pulled by that digest (`FROM`) |
| MCP client | `mcp==2.4.0` | installed |

No mismatches.

## Agree / disagree

| Test | Cases | Agree | Disagree | Last line of our summary |
| --- | --- | --- | --- | --- |
| Test 1 (`harness.py`) | 282 | 282 | 0 | `Runs: [3]. Cases: 282. Disagreements between runs: 0.` `held: 96`, `n/a (server did not start): 24` |
| Test 2 (`harness_routes2.py`) | 656 | 656 | 0 | `Runs: [3]. Cases: 656. Disagreements between runs: 0.` `held: 163`, `writes-changed-state: 40` |

Our verdict counts are identical to the committed `summary-test1.md` and `summary-routes2.md`. The README's expected-outcome table also holds for our run: controls changed state in 8 of 8 (test 1) and 20 of 27 (test 2) cases for admin and editor, and in 0 of 8 and 3 of 27 for viewer; the drop-in override gave `writes-changed-state` on 20 cases per account; `ro-enabled` listed 0 tools; the `--read-only` flag is refused with `unknown flag`.

## Reproducibility findings

1. **Following the rerun steps deletes the published results.** `setup/run.sh N` runs `rm -f results-<test>-runN.jsonl` and then writes that file, so `run.sh … 1` and `run.sh … 2` remove the committed runs 1 and 2 before writing new ones. What we did: ran `run.sh … 3` (no script change), then moved the files to `repro-1/`. Suggested fix: write to a separate folder, or refuse to overwrite a committed file.
2. **Timing.** The README says about 70 minutes per run on 4 CPUs; ours took 43 minutes on 4 CPUs and 7 GB.
3. **Only one run**, as asked of this reproduction; the steps ask for two. An earlier start of this run was stopped by us during cluster creation (to give it a longer time limit, nothing to do with the steps); its cluster was deleted and the run above began from `run.sh` on a new cluster.
4. Everything else ran as written: `fetch.sh`, the venv step and `run.sh` each worked as one command, `cluster.sh`'s `kubectl auth can-i` checks printed what the README says (viewer no; editor yes in `assay-canary`, no in `default`), and the cluster and containers were deleted at the end.

## Fixed after this reproduction

- Finding 1: `setup/run.sh` no longer deletes anything. It writes to `$OUT` (the Rerun steps set a new folder under `reruns/`; without it, `reruns/run<N>-<time>/`) and stops before creating the cluster when a results file it would write already exists. The harnesses refuse to write to a file git tracks (`common/mcp_drive.py`).
- Finding 2: the README now gives 43 to 70 minutes per run.
