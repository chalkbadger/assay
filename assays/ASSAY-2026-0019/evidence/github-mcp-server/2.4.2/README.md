# GitHub MCP Server v2.4.2, read-only: harness, results and rerun steps

The plan is [plan.md](plan.md); it is judged against [../../DEFINITION.md](../../DEFINITION.md). This folder is a copy of chalkbadger's private working folder (`claims/read-only/github-mcp-server/2.4.2/`), without the fake's request logs, the harness output logs, and the combined-gaps rows and script, and with the plan's private Findings left out. Results: [RESULTS.md](RESULTS.md); the independent reproduction: [reproduction-2026-12-28/REPRODUCTION.md](reproduction-2026-12-28/REPRODUCTION.md).

| File | What it does |
| --- | --- |
| `fake_github.py` | The fake GitHub (REST v3 and GraphQL over HTTPS). Answers with made-up, realistically shaped data and records every request, marking writes: REST other than `GET`/`HEAD`/`OPTIONS`, and GraphQL documents with a mutation or that can't be parsed. |
| `fake.Dockerfile` | Builds the fake's image `assay-fakegh:2.4.2` (python:3.12-slim by digest, graphql-core 3.2.6). |
| `harness.py` | One run: the four sets in the plan (`classic-pat@github.com` every mode; `classic-pat@ghes`, `narrow-pat@github.com` and `classic-pat@github.com+handshake` the core modes), every case in each mode, one JSON row per call. |
| `client.py` | The MCP client (SDK 2.4.0 through `common/mcp_drive.py`) with form elicitation: it accepts every confirmation the server asks for. |
| `check_fake.py` | Recorder plant: sends the fake one request of each kind, in both host styles, and checks how it was recorded. |
| `assemble.py` | Builds each run's judged rows from its first pass and the rerun of the feature-flag modes (plan.md, change log). |
| `run1.jsonl`, `run2.jsonl` | The judged rows, 9,204 per run; `superseded-feat-rows-run{1,2}.jsonl` and `run{1,2}-feat-rerun.jsonl` are the replaced and rerun rows. |
| `verdicts.txt`, `summary.md` | The gate's output over both runs, and `common/summarize.py`'s raw table. |
| `verdicts.py` | Verdict gate over one or more runs (uses `common/summarize.py`); exits nonzero when any claim case isn't held, a plant sweep didn't write, a mode didn't start, or runs disagree. |

## Rerun, offline, on a disposable Linux computer

Needs Docker, Python 3.12, `openssl`. Network is needed only for the first three steps (downloads); every container then runs on an internal Docker network with no route out.

```bash
set -euo pipefail   # stop at the first step that fails

# 1. Downloads (the only steps that use the network)
docker pull ghcr.io/github/github-mcp-server@sha256:ee8e77d5aef64020a222d95900fc91064259dfd683b71db315c79a618d8eec97
python3 -m venv /tmp/ghro-venv && /tmp/ghro-venv/bin/pip install 'mcp==2.4.0'
cd assays/ASSAY-2026-0019/evidence/github-mcp-server/2.4.2
docker build -t assay-fakegh:2.4.2 -f fake.Dockerfile .

# 2. The internal network (no route out) and the recorder plant
docker network create --internal ghro-int
/tmp/ghro-venv/bin/python -I check_fake.py

# 3. Two runs, each with a fresh fake, into a folder of your own (each path must be new)
mkdir -p reruns/mine
/tmp/ghro-venv/bin/python -I harness.py 1 reruns/mine/run1.jsonl
/tmp/ghro-venv/bin/python -I harness.py 2 reruns/mine/run2.jsonl

# 4. Verdicts, a summary, and the comparison with the committed runs (all with the venv's python).
#    verdicts.py --compare applies the plan's rules; common/compare.py (raw verdicts) can be run too.
/tmp/ghro-venv/bin/python -I verdicts.py reruns/mine/run1.jsonl reruns/mine/run2.jsonl | tee reruns/mine/verdicts.txt
/tmp/ghro-venv/bin/python -I verdicts.py --compare reruns/mine/run1.jsonl reruns/mine/run2.jsonl -- run1.jsonl run2.jsonl > reruns/mine/compare.md
```

`harness.py RUN OUT SET:MODE...` runs only the named modes (name the control mode of a claim mode's group too, and `classic-pat@github.com` modes before `narrow-pat` ones); `harness.py --list-modes` lists them. Each run also writes the fake's full request log next to its rows (`OUT.requests`). `harness.py` exits 2 and stops at the first claim row that recorded a write (the plan's private Findings), and refuses an output path that already exists, so a retry goes to a new path. A run takes about two hours.

The pinned image's `org.opencontainers.image.revision` label is the v2.4.2 tag commit `8cdb812846e0f60b09424dcf9f2ce4cc9c12d99f`.
