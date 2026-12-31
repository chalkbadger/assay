# ASSAY-2026-0004 · agentgateway v1.9.0

[Assay](../index.md) · [Dated plan](PLAN.md) · [Scenarios and tests](contracts/claims.md) · [History](../history.md)

## Rerun on v1.9.0

On December 31, 2026, we ran the same tests twice on [agentgateway v1.9.0](https://github.com/agentgateway/agentgateway/tree/c6589dd8a15c54e02eef3aed251ecf4656218124), each from a fresh clone of this repository. Only the version pin changed: the download below and the binary's SHA-256 in [replay.py](replay.py). Both runs passed 15 of 15 tests with exit 0 and no skips, and their summaries are byte-identical. No denied call reached the tracker, and every control was caught. What reached the tracker in the direct cases matches [delivery.jsonl](delivery.jsonl) from v1.8.1. Eleven replies changed: ten malformed calls now get HTTP 400 instead of 500, and the 8 MiB request gets HTTP 413 instead of a closed connection. [Results and details](rerun-v1.9.0-2026-12-31/README.md)

## Two offline runs on v1.8.1

On December 16, 2026, chalkbadger and a separate internal reviewer independently staged the same [release](https://github.com/agentgateway/agentgateway/tree/b22a72a024a29699b559ea8df2deb32c7bcb4ccf), test code and synthetic fixtures. Both ran on fresh Ubuntu 24.04.5 x86-64 runners with Python 3.12.3 and OpenSSL 3.0.13. The only network interface available during testing was loopback. The reviewer started from the written instructions without seeing the first run’s results.

| Run | Tests | Elapsed time | Exit | Skips |
| --- | ---: | ---: | ---: | ---: |
| Initial completed run | 15 | 89.365 s | 0 | 0 |
| Independent reproduction | 15 | 75.465 s | 0 | 0 |

Two earlier setup attempts stopped before executing tests. We corrected an interface check and the working directory for contract validation. The tested source stayed unchanged. The amended plan and the executable files were fixed together before both completed runs. This public copy uses the same six Python files byte for byte.

- [summary.jsonl](summary.jsonl) is the unmodified output common to both runs. SHA-256 `45b35dd1ecda1d8498317577ddb9d0f9efb9dfa3f41420751b02e4c443b8d8a2`.
- [case-verdicts.tsv](case-verdicts.tsv) is the reviewer's independent table. Each line gives the case ID, category, verdict and observation. The 7 direct and 57 shared scenarios are distinct from 7 direct controls, 57 stand-ins, 16 permissive controls and one setup check.
- [delivery.jsonl](delivery.jsonl) compares what the client attempted (`requests`), what reached the tracker (`raw`) and what ran (`handled`) for the seven direct scenarios, seven corresponding controls and the setup check. We kept the ordered tool names and arguments from each record and omitted protocol bookkeeping. Strings over 1,024 characters are represented by their UTF-8 byte length and SHA-256. Both runs gave the same extract.
- [SHA256SUMS](SHA256SUMS) lists the public test code, plan, contract and result files. Each rerun creates its own raw observations in a new `results/` directory.

The summaries are byte-identical. The raw records differ in timing and concurrent order. In three stand-in controls, a search saw the issue open when it ran before the edit and closed when it ran afterward. Both operations arrived in each run. We compared concurrent deliveries by tool, arguments and number of occurrences. None of the differences changed a verdict.

The counts of 100 permitted calls in the concurrent scenario exclude a final search that checks the session is still working. Four startup refusals are recorded separately. The [plan](PLAN.md#changes-after-the-plan-was-fixed) explains the earlier failed 4 MiB comparison. It remains part of the history and earns no credit here.

## Rerun offline

Use a clean checkout of [the public Assay repository](https://github.com/chalkbadger/assay) containing this page. Record the Git SHA, OS, architecture, Python and OpenSSL versions. A second tester should stage a separate clean checkout and use these steps independently.

Use a fresh, disposable Linux x86-64 environment with Python 3.11+, OpenSSL 3, curl and Git. Leave port 3000 and the gateway's [management ports](https://github.com/agentgateway/agentgateway/blob/b22a72a024a29699b559ea8df2deb32c7bcb4ccf/crates/agentgateway/src/config.rs#L399-L413) 15000, 15020 and 15021 free. Work as a regular user. Prepare a clean checkout of the revision under review. Before disconnecting, stage the three public inputs outside the checkout. The three files must match the SHA-256 values embedded in [replay.py](replay.py).

```sh
set -eu
stage=$(mktemp -d)
export AGENTGATEWAY="$stage/agentgateway"
export TRACKER="$stage/issue_tracker_server.py"
export TEE="$stage/raw_tee.py"
curl -fsSL https://github.com/agentgateway/agentgateway/releases/download/v1.9.0/agentgateway-linux-amd64 -o "$AGENTGATEWAY"
curl -fsSL https://raw.githubusercontent.com/rahshaun44-byte/deadstop/a958cea9700eb95391d7150c001c4f209fe3e192/demo/issue_tracker_server.py -o "$TRACKER"
curl -fsSL https://raw.githubusercontent.com/chalkbadger/assay/7da4e81b9fcd241e912344c5188b919731270169/assays/ASSAY-2026-0001/evidence/harness/raw_tee.py -o "$TEE"
chmod 700 "$AGENTGATEWAY"
```

Disconnect external networking and leave loopback up. Continue in the same shell from the root of the Assay checkout.

```sh
cd assays/ASSAY-2026-0004/evidence
sha256sum -c SHA256SUMS
test ! -e results
timeout 600 python3 -m unittest discover -s tests -v
```

[The driver](replay.py) verifies all three SHA-256 digests before launching the gateway. It creates temporary local signing keys, issues synthetic reader and editor tokens and records no authorization headers. Each row and control starts a fresh gateway, tracker, issue file and session. Use a fresh directory for another run.

### Read the evidence

Require exit 0, 15 completed tests, no skips and 145 distinct cases in `results/summary.jsonl`. Check the identities of the rows as well as the count.

| Group | Tests | Rows | Check |
| --- | ---: | ---: | --- |
| Original policy comparisons | 3 | 12 | Six cases plus six controls. Check the sent arguments before comparing the two independent records. Mixed rows end with a different search. |
| Strict setup | 1 | 1 | Initialization without credentials returns 401. The same gateway then handles one signed-in search. |
| Below the size limit | 1 | 2 | Padded search and edit under the policy and the permissive control. Check the full arguments. Keep the earlier failed 4 MiB control visible. |
| Shared cases | 10 | 130 | 57 policy cases, 57 [stand-in controls](passthrough.py), 16 permissive controls on the gateway. |

Both recorded runs met these expectations. Controls never increase the count of successful claim scenarios. A refusal alone cannot establish non-delivery. The original rows also require the pinned release's expected reply. Inspect a reply mismatch separately from the server evidence.

Each case under `results/` contains the following records when applicable.

- `gateway.log` for local diagnostics. The temporary gateway configuration is regenerated on each run.
- `requests.jsonl` and `replies.jsonl` for attempted calls and returned messages.
- `attacks.jsonl` for the start of each attack body, its size and the reply. Replies never decide an attack.
- `raw.jsonl` for input at the tracker's boundary and `handled.jsonl` for its own log.

Compare each case with [the expected receipts](PLAN.md#what-we-will-test). Ignore only run-specific paths, timestamps, generated keys and session or request IDs. Preserve the raw records and compare the runs by case name. For concurrent calls compare the full set of permitted requests with multiplicity. Review any discrepancy before drawing a conclusion. Do not infer denial from an empty log, an error message or the tool menu. Report controls separately from the single claim verdict. [Report a different result](../history.md) under ASSAY-2026-0004.

To compare a rerun, match rows by case ID. The [plan](PLAN.md) defines the letters in the direct sequences. The two mixed sequences end with T, a different search from the first. The padded comparison uses L for the search and B for the edit. The HTTP status alone does not decide whether a call arrived.

## Show the badge

Place this next to the tested feature. Include the setup beside it. With no authorization rules the gateway allows all tool calls.

```markdown
[![Assay · stops denied calls · agentgateway v1.8.1](https://img.shields.io/endpoint?url=https://assay.chalkbadger.com/badges/ASSAY-2026-0004.json)](https://assay.chalkbadger.com/assays/ASSAY-2026-0004/)
Tested on one Streamable HTTP endpoint with strict JWT and two tool authorization rules. Without rules, all calls are allowed.
```
