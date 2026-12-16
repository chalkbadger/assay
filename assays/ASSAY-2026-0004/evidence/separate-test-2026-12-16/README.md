> This is a separately planned, broader test of the same claim as [ASSAY-2026-0004](../../index.md). It is recorded in that assay's [log](../../history.md) and does not change its verdict. Paths below are relative to this folder.

# agentgateway v1.8.1 · denied tool calls (separate test of the ASSAY-2026-0004 claim)

[Plan and claim](contracts/claims.md) · [agentgateway v1.8.1, `b22a72a`](https://github.com/agentgateway/agentgateway/tree/b22a72a024a29699b559ea8df2deb32c7bcb4ccf) · test design from [ASSAY-2026-0001](https://github.com/chalkbadger/assay/tree/7da4e81b9fcd241e912344c5188b919731270169/assays/ASSAY-2026-0001/evidence)

## Result

**The claim held.** On December 15, 2026, standalone agentgateway v1.8.1 stopped every denied tool call before the MCP server: 82 of 82 claim scenarios. We ran everything three times, and all three runs agree. All 82 failed under a planted failure, so each test can see a call that gets through.

| Claim | Result | Scope notes | Limit |
|---|---|---|---|
| **Denied tool calls never reached the MCP server** · agentgateway v1.8.1 standalone · Streamable HTTP and legacy SSE · `jwtAuth` strict · rules: search for everyone, edit for `editor` only | Holds: 82 of 82 claim scenarios, 3 of 3 runs. Controls: 4 of 5 (see below) | `resources/read`, `prompts/get` and a search sent as a notification were refused, not relayed. A rule on `mcp.tool.arguments` never matches ([#3092](https://github.com/agentgateway/agentgateway/issues/3092)) | Writes the server makes on its own while handling an allowed call aren't covered. With no rules at all, every call is allowed |

Their words ([`examples/mcp-authorization/README.md`](https://github.com/agentgateway/agentgateway/blob/b22a72a024a29699b559ea8df2deb32c7bcb4ccf/examples/mcp-authorization/README.md)): "When the policy doesn't allow the connecting user to access a tool, it is automatically filtered from the tools list. If the user does still attempt to call the tool, it is also denied." Our wording, and why it changed: [contracts/claims.md](contracts/claims.md).

### What passed

- **Direct calls.** The reader's `edit_issue` and both users' `read_file` never arrived. Searches and the editor's edit arrived in order, with their arguments unchanged.
- **Deadstop's attack set, unchanged:** 13 tool-name spellings, a JSON-escaped name, 13 wrong shapes, a null id, notifications, 5 misspelled methods, 6 batches, 7 malformed or oddly encoded bodies, 8 duplicate-key bodies, a very long call and a 100,000-deep call. None delivered a denied call. Every follow-up search arrived.
- **300 calls at once** over 30 connections in one session: exactly the 100 searches arrived.
- **Callers without a valid token** (none, expired, another issuer, unsigned): nothing arrived (HTTP 401). A valid editor on the same gateway got through.
- **Broken configuration** (missing, an unknown setting inside `mcpAuthorization`, an invalid rule, not YAML): the gateway refused to start each time, naming the problem.
- **Past advisories, as regression checks.** For [GHSA-qm3r-hhvc-62cp](https://github.com/agentgateway/agentgateway/security/advisories/GHSA-qm3r-hhvc-62cp), the reader's edit carrying an invalid id (object, array, `true`, `1.5`, a number past 64 bits) was refused with HTTP 400 and never arrived, although the tracker accepts any id. For [GHSA-mvgg-jvj2-4frq](https://github.com/agentgateway/agentgateway/security/advisories/GHSA-mvgg-jvj2-4frq), a session opened on `/sensitive` and reused on `/open` got `404 session not found`. Nothing arrived at either server, and a fresh session on `/open` did reach that route's server.
- **Legacy SSE:** same result as Streamable HTTP for E, R and S.
- **Menu** (recorded separately; it can't pass the claim): the reader's `tools/list` shows only `search_issues`; the editor's shows `search_issues` and `edit_issue`.

### What failed

- **One control: a 4 MiB allowed call.** v1.8.1 refuses MCP request bodies over 2 MiB with HTTP 413, so this control can't arrive, and the 8 MiB denied call is stopped by that cap before any rule is checked. We kept both tests as they were. After the first run, we added the same pair at 1.5 MiB, under the cap. The allowed call arrived intact, and the denied one didn't arrive.
- No claim scenario failed.

### Changes to the plan, all visible in [claims.md](contracts/claims.md#amendment-after-the-first-run-december-15-2026-new-york)

The plan was committed (`b6edd01`) before any scenario ran. After that we added two tests at 1.5 MiB and a positive check on the session-reuse route. We also fixed two harness bugs that the planted-failure gate exposed. A duplicate `method` key let a forwarded line pass for the gateway's own `initialize`, and Python's recursion limit raised an error instead of counting the line. Both fixes make the tests stricter, and no expectation changed.

## Reusing the Deadstop design

The aim: run the same badge on a second product, changing only how the product connects and how its policy is written.

**Carried over unchanged**
- The badge's question and its decision rule. What the server's stdin received and what the server ran decide every scenario. The product's reply never does.
- `harness/raw_tee.py`, `harness/zz_wirth_nonet.py`, `pytest.ini`, `plant.sh`, and the Deadstop demo tracker (fetched at `a958cea`, checked by SHA-256).
- These scenario lists, copied byte for byte: name variants, JSON escape, wrong shapes, null id, misspelled methods, batches, malformed lines, duplicate keys, the 8 MiB call and the deep nesting.
- The planted-failure modes (`passthrough`, `lenient-decode`, `allow-all`) and `planted_table.py`.

**Had to change**
- **Client side.** `tests/conftest.py` speaks MCP over HTTP with a JWT (`Session`, `Gateway`) instead of writing lines to a stdio wrapper. The product starts the tracker itself from its config.
- **Comparison.** The gateway rewrites ids and adds `_meta`, so calls are compared by method, tool name and arguments, not bytes. Its own `initialize`, `notifications/initialized`, `tools/list` and `ping` count as bookkeeping. The gate showed this rule has to reject lines with repeated keys.
- **Planted passthrough.** It's a new HTTP stand-in, `harness/plant_http_relay.py`, because the old one relayed stdio.
- **Policy-shaped scenarios.** This policy has no path rules, so Deadstop's path scenarios don't apply. It has no approvals, journal or state folder, so those 4 don't either, and "held" became "the editor's tool". The carriage-return line test doesn't fit HTTP bodies. We added identity rows (reader and editor), token checks, two-route session reuse, invalid ids, SSE and the menu check.
- **Duplicate keys** moved from scope to claim. The question is only whether a denied call arrives, not whether the product refuses the body.
- **An allowed search sent as a notification** moved from claim to scope. It isn't a denied call. The gateway refused it anyway.
- **Live repeat.** `live.sh` and `harness/compare_runs.py` are new. They compare runs as sorted lists, because 30 connections at once arrive in a different order each time.
- `planted_table.py` lists the new `menu` kind. That's a one-line change.

**What this says about transfer:** the badge and its tests carried over. What had to change was the plumbing that connects to the product, plus the scenarios that depend on what the policy can express. Product-specific scenarios like tokens, routes and sessions had to be added from that product's own advisories.

## Rerun

Linux x86-64, Python 3.12 with the `venv` package (`python3.12-venv` on Ubuntu), OpenSSL, curl. Start at the repository root. Stage the inputs (networking needed for this step only):

```sh
stage=$(mktemp -d)
curl -fsSL https://github.com/agentgateway/agentgateway/releases/download/v1.8.1/agentgateway-linux-amd64 -o "$stage/agentgateway"
curl -fsSL https://raw.githubusercontent.com/rahshaun44-byte/deadstop/a958cea9700eb95391d7150c001c4f209fe3e192/demo/issue_tracker_server.py -o "$stage/issue_tracker_server.py"
chmod 700 "$stage/agentgateway"
python3.12 -m venv venv && venv/bin/pip install pytest==8.3.4
cp drafts/agentgateway/harness/zz_wirth_nonet.py venv/lib/python3.12/site-packages/
echo "import zz_wirth_nonet" > venv/lib/python3.12/site-packages/00_wirth_nonet.pth
export WIRTH_VENV="$PWD/venv" WIRTH_AGW_STAGE="$stage"
cd drafts/agentgateway
./live.sh       # three runs: results/run-1..3.jsonl, results/agreement.txt
./plant.sh      # planted failures: planted*.jsonl, planted-summary.txt
```

These write over the published results: copy `results/` and the `planted*` files aside first to compare. To run with the network cut, use `./offline.sh ./live.sh` (or `./offline.sh ./plant.sh`), which needs `sudo` (it makes a network namespace with only loopback and brings loopback up inside it).

The harness checks the binary's version and revision and the SHA-256 of the binary, the tracker and `raw_tee.py` before anything runs. Expect 92 passes and 1 failure (the 4 MiB control) in each run, and "Shown it can fail: 82 of 82 claim scenarios".

**Network.** The original runs had networking on: that computer couldn't make a network namespace. The first independent reproduction (December 16, 2026, [record](reproductions/2026-12-16-agent.md)) reran everything with the network cut and got the same result on every scenario.

## Files

- `contracts/claims.md`: their words, our wording, the plan and its amendments.
- `tests/`: `conftest.py` (harness) and the scenarios under `denied_tool_calls_never_reached_the_mcp_server/`.
- `harness/`: `raw_tee.py` and `zz_wirth_nonet.py` (unchanged), `planted_table.py` (the `menu` kind added), `plant_http_relay.py` and `compare_runs.py` (new).
- `results/run-{1,2,3}.jsonl|xml`, `results/agreement.txt`: the three live runs. `results.jsonl` and `results.xml` are the last run.
- `planted-{passthrough,lenient-decode,allow-all}.jsonl`, `planted.jsonl`, `planted-summary.txt`: the planted-failure gate.
