# ASSAY-2026-0017 · Bifrost v2.9.2

[Assay](../index.md) · [Dated plan](PLAN.md) · [Results](results/README.md) · [Harness](harness/README.md) · [History](../history.md)

Everything a reader needs to rerun this assay offline and compare with our results. No model, token, real MCP server or personal credential is used. The keys are synthetic (`sk-bf-assay-restricted`, `sk-bf-assay-editor`, `sk-bf-assay-allowall`) and live only in each case's throwaway database.

| What | Where |
| --- | --- |
| The plan, fixed December 18, 2026, with its dated changes | [PLAN.md](PLAN.md) |
| The harness that made the results, and its own tests | [harness/](harness/README.md) |
| Every case and its verdict, the whole run, and the machine it ran on | [results/v2.9.2-arm64/](results/README.md) |
| A recount from the raw records, without the harness's judge | [results/recount.py](results/recount.py) |
| The independent reproduction and the combined bypasses | [results/README.md](results/README.md#independent-reproduction) |
| SHA-256 of every file here | [SHA256SUMS](SHA256SUMS) |

## Rerun offline

You need Linux or macOS with Docker, git, curl and `shasum`, and a clean checkout of [the public Assay repository](https://github.com/chalkbadger/assay) containing this page. Record the Git SHA. The judged run is `linux/arm64`; on an x86-64 machine stage `amd64` instead, and report your results apart from the arm64 verdicts, as the plan says.

1. Check the files, then download the three pinned inputs while networking is on. `stage.sh` checks each against the SHA-256 in the plan: the Bifrost `transports/v2.9.2` HTTP binary from `downloads.getmaxim.ai`, the [Deadstop v0.1.2 issue tracker](https://github.com/rahshaun44-byte/deadstop/blob/a958cea9700eb95391d7150c001c4f209fe3e192/demo/issue_tracker_server.py) and [Assay's byte recorder](https://github.com/chalkbadger/assay/blob/7da4e81b9fcd241e912344c5188b919731270169/assays/ASSAY-2026-0001/evidence/harness/raw_tee.py).

   ```sh
   cd assays/ASSAY-2026-0017/evidence
   shasum -a 256 -c SHA256SUMS
   sh harness/stage.sh /tmp/bifrost-stage arm64     # or amd64
   ```

2. Run every case in a fresh container with networking off (`--network none`), as an unprivileged user. The container image is pinned by digest in `run-offline.sh`; Docker pulls it on first use, so pull it before cutting the network if you prefer: `docker pull python:3.12-slim@sha256:df5f432ededef71dda688441d1e57f631b2427541ac6cce5cf65da41745d3f76`.

   ```sh
   sh harness/run-offline.sh /tmp/bifrost-stage /tmp/bifrost-out
   ```

   It refuses to start when the harness folder has uncommitted changes, or when the output folder already exists. Inside, `run.py` checks that there is no route out, checks every hash again (binary, tracker, recorder and the two committed datasheets), and starts a fresh Bifrost, SQLite config store, tracker and issue file for each case. It exits 0 only when every claim is held, every plant caught and every control ok.

   On a small machine Bifrost can be slow to load its datasheets with 3 cases at once and fail to start, which makes a case CAN'T TELL rather than a pass. Rerun that case's group one at a time, with its plants, in a new output folder: `sh harness/run-offline.sh /tmp/bifrost-stage /tmp/bifrost-out2 --jobs 1 --only '^row3-a-'` (use the case name up to its last part).

3. Compare your `run/summary.tsv` with ours, case by case, and recount from your own raw records (the `diff` line needs bash):

   ```sh
   diff <(cut -f1,6 results/v2.9.2-arm64/summary.tsv) <(cut -f1,6 /tmp/bifrost-out/run/summary.tsv)
   python3 results/recount.py /tmp/bifrost-out/run
   ```

   The verdict column should match on all 628 cases. The `detail` column can differ in the order of concurrent calls (`many-at-once`).

The harness's own tests use a fake gateway, need Python 3.10 or later, and never count as evidence:

```sh
TRACKER=/tmp/bifrost-stage/issue_tracker_server.py TEE=/tmp/bifrost-stage/raw_tee.py python3 -m unittest discover -s harness/tests -v
```

### Read the evidence

Each case folder under `run/cases/` holds the case's `config.json`, Bifrost's log, the requests sent and replies received, the byte recorder's raw input at the tracker (`raw.jsonl`) and the tracker's own call log (`handled.jsonl`). Files over 1 MiB are gzipped.

| Kind | Cases | Passes as | Meaning |
| --- | ---: | --- | --- |
| claim | 244 | held | Nothing denied arrived, and the allowed search did |
| plant | 305 | caught | With the protection removed, the denied call arrived |
| control | 3 | ok | Bifrost reads the header that row 9 depends on |
| recorded | 76 | recorded | The allow-all key on attacks where the plan lets the stand-in decide |

The 244 claims are 63 for the plan's ten rows and its size pair, 151 shared attacks (37 on `/v1/mcp/tool/execute`, 57 on `/mcp` and 57 on `/mcp/tracker`), and 30 repeats of the name attacks with unprefixed tool names on the two gateway routes. Only the recorder and the tracker's log decide: Bifrost refuses a denied call on `/mcp` with HTTP 200 and `isError: true`, so a reply never decides a verdict. A held claim counts only when every plant and control behind it did its job in the same run.

[Report a different result](https://github.com/chalkbadger/assay/issues/new?title=ASSAY-2026-0017%20challenge) under ASSAY-2026-0017.
