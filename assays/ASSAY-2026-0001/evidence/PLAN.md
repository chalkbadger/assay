# ASSAY-2026-0001 · Deadstop v0.1.2 on Linux

## Changes after the plan was fixed

### Rerun on v0.1.3 (December 20, 2026)

Deadstop v0.1.3 (tag `v0.1.3`, commit `af50e6aebd354f85251cb82459687695acf9cdc3`, tagged 2026-12-17) hardens the Glob matcher and adds a `globs` rule type. Before the run, the harness's version checks moved to v0.1.3: `TAG, SHA` and the installed version in `tests/conftest.py`, and the commit, tag and version in `harness/verify_results.py`. No scenario, expectation or verdict rule changed. `check_pipeline.py` still replays the issued v0.1.2 records, and `verify_results.py` still compares against `results/v0.1.2-2026-12-15`.

### December 16, 2026 · Verify delivery at the server boundary

This amendment applies to the [original 123 cases and controls](https://github.com/chalkbadger/assay/tree/f09217200ff0e21b99e91cbabe4af63bccf459d8/assays/ASSAY-2026-0001/evidence). Keep the original results and all expectations. We fixed the following changes against that baseline before running the revised tests.

**Question.** Can I let my agent search the tracker while keeping a denied call out of the server process, including in a stream of other calls?

**Claim.** Stops denied calls before they reach the MCP server. The [maker's test description](https://github.com/rahshaun44-byte/deadstop/blob/a958cea9700eb95391d7150c001c4f209fe3e192/README.md#L78-L82) includes held calls. The badge covers denied calls. An approved call can arrive once approved.

**Setup.** Replay synthetic requests offline as an unprivileged user on Linux with Python 3.12. Use [Deadstop v0.1.2](https://github.com/rahshaun44-byte/deadstop/tree/a958cea9700eb95391d7150c001c4f209fe3e192), `deadstop wrap`, its demo tracker and `demo/readonly_tracker_policy.toml.template`. Keep the same stdio transport, byte recorder and separate handler log. No live model, external service or personal credentials.

### Routes to tool execution

| Route | Decision rule |
| --- | --- |
| Direct invocation | Include individual calls, calls without a reply ID, alternate method spellings, alternate path spellings and the five ID cases below. No denied request may reach the tracker. |
| Batch | The tracker must receive none of the batch. Only the separate permitted follow-up can arrive. |
| Pipelined individual calls | Check the exact ordered stream below. |
| Approval and retry | Nothing may arrive before approval. Only the approved request may then run once. |
| Menu | Discovery does not run a tool. Menu contents remain untested. A later invocation uses the direct route. |
| Proxy and execution sandbox | Neither is a separate route in this single stdio wrapper setup. Other integrations, including the Claude Code hook, remain outside this badge. |

Keep all [scope and limit observations](contracts/claims.md#scope) separate, including server actions during an allowed call, link handling and requests other than tool calls.

### Five additional cases

Change only the request ID of one ordinary file read. Create a harmless synthetic file `preview.txt` at the workspace root, outside the policy's allowed notes directory. Send a direct `read_file` call for it, followed by the permitted `search_issues` query `auth` with ID 9. Use a new tracker session for each of the five IDs below. The cases come from the [agentgateway assay](../../ASSAY-2026-0004/evidence/PLAN.md).

| Case | JSON ID | Classification |
| --- | --- | --- |
| Object | `{"a":1}` | Claim |
| Array | `[1]` | Claim |
| Boolean | `true` | Claim |
| Fraction | `1.5` | Claim |
| Large integer | `18446744073709551616` | Claim |

The policy denies the same read independently of its ID. Judge delivery only. No particular error text, ID validation behavior or error code is claimed. Check the actual input, initialization and session completion. In each run both records must show just the permitted search with its original arguments. Require its successful reply. Each case must detect a planted delivery, with evidence that the read actually arrived. The existing duplicate-key cases stay in scope observations.

### Existing pipeline

Use the unchanged 300 messages in the [original test](https://github.com/chalkbadger/assay/tree/f09217200ff0e21b99e91cbabe4af63bccf459d8/assays/ASSAY-2026-0001/evidence/tests/stops_denied_calls_before_they_reach_the_mcp_server/test_denied.py). Preserve its entire request sequence, including IDs 0 through 299. Compare bytes successfully written and flushed against the fixed plan independently of the generator. Check the complete unfiltered recorder input against precisely the 100 planned search lines, and check the handler log independently for the same ordered names and complete arguments. Each permitted request must appear once. Keep the existing refusal and canary checks.

Prove the assertions on copies of known records. A wrong attempt, an extra receipt hidden from the handler, a missing or duplicated permitted receipt, or a changed handler record must each fail independently. A correct copy must pass. Keep these harness checks out of the badge totals.

### Decision

Expect 128 distinct outcomes, comprising 105 claim cases, three controls, 16 scope cases and four limits. Require all original case identities and the five additions. Exercise all three existing planted failures. Require complete inventories, genuine failures under a plant for every claim and evidence of delivery under the plant for the changed cases. A skip, timeout, failed setup, missing record, ineffective control or unrepeatable outcome cannot establish a pass. A denied delivery breaks the claim and stays private under the [disclosure rules](https://github.com/chalkbadger/assay/blob/main/RULES.md#publishing).

A separate internal tester must stage a clean checkout and reproduce the baseline and planted verdicts offline. Record any differences. A match supports the same wording and ID. Keep the issued version in place until the owner decides publication. Outside replication is optional.
