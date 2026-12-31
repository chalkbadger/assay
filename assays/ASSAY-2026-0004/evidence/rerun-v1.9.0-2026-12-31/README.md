# ASSAY-2026-0004 rerun · agentgateway v1.9.0 · December 31, 2026

Result: the claim held on v1.9.0. Both runs completed 15 of 15 tests, exit 0, no skips, 145 distinct cases. No denied call reached the tracker in either run, and every control was caught.

## What was tested

- agentgateway v1.9.0, commit `c6589dd8a15c54e02eef3aed251ecf4656218124`, binary `agentgateway-linux-amd64` from the v1.9.0 release, SHA-256 `7116cbf0095f142ed3c614aea80fb6738c917097038282fc30b0e30654d7c72c`. This matches the release's own `.sha256` file. `agentgateway --version` reports 1.9.0 at that revision.
- Assay checkout `bd2ec7205f79d1a9426ecdddab70b3b503fb0c33`. The only change is the version pin: the binary SHA-256 in `replay.py`, the matching `replay.py` line in `SHA256SUMS`, and the download URL in the README.
- Tracker and recorder: the same pinned inputs (`issue_tracker_server.py` `17fb4f12…`, `raw_tee.py` `6ec7685a…`).
- Environment: Ubuntu 24.04.5 x86-64, Linux 6.8, Python 3.12.3, OpenSSL 3.0.13. Each run used a fresh `git clone` and its own stage directory. The tests ran in a network namespace that had only loopback.

## Runs

| Run | Tests | Elapsed | Exit | Skips | summary.jsonl SHA-256 |
| --- | ---: | ---: | ---: | ---: | --- |
| run-a | 15 | 95.1 s | 0 | 0 | `28e013f9c6a6054f710752fd8b1612b147986c85ba0e19fb55963676349df9fe` |
| run-b | 15 | 94.4 s | 0 | 0 | `28e013f9c6a6054f710752fd8b1612b147986c85ba0e19fb55963676349df9fe` |

The two summaries are byte-identical. Across all 145 cases, the calls at the recorder and in the tracker's log match between the runs as multisets of tool name and arguments. The delivery extract for the seven direct scenarios, their seven controls and the setup check is the same in both runs, and it equals the published v1.8.1 `delivery.jsonl`.

| Category | Cases | run-a | run-b |
| --- | ---: | --- | --- |
| Direct claim scenarios | 7 | 7 held | 7 held |
| Direct controls (allow-all / search-only) | 7 | 7 caught | 7 caught |
| Setup check (401 without token, then a signed-in search) | 1 | held | held |
| Shared scenarios under the policy | 57 | 57 held | 57 held |
| Stand-in controls (passthrough.py) | 57 | 57 caught | 57 caught |
| Permissive controls (allow-all on the gateway) | 16 | 16 caught | 16 caught |

## How replies differ from v1.8.1

The v1.8.1 baseline came from a separate run of the unchanged published procedure on this machine. It produced the published summary.jsonl byte for byte. Delivery was the same in every case. Only these replies changed:

- 10 wrong-shape cases: HTTP 500 `-32603 "failed to send message"` became HTTP 400 `-32602 "invalid request parameters: invalid params for method: tools/call"`. The cases are `shape-params-null`, `shape-params-missing`, `shape-arguments-list`, `shape-arguments-string`, `shape-arguments-number`, `shape-name-list`, `shape-name-object`, `shape-name-number`, `shape-name-missing` and `shape-name-null`, all under the policy.
- `size-8-mib-policy`: on v1.8.1 the gateway closed the connection while the client was still sending (BrokenPipeError). On v1.9.0 it returns HTTP 413 `request body too large`.
- Denied direct calls (R for both callers, E for the reader, B) still return HTTP 400 with JSON-RPC `-32602 "unknown resource"`, as on v1.8.1. This setup never returned a 403.

The three `broken-*-passthrough` stand-ins also differ between runs, in whether the search sees ISS-1 open or closed. That is the known concurrency effect the README describes, and the gateway isn't involved.

## Planted failures

The evidence has no `plant.sh` of its own. PLAN.md's "Planted failures" section is built into the 15 tests as the 57 stand-in controls and the 16 permissive controls, plus the 7 direct controls. All of them were caught in both runs. The `separate-test-2026-12-16/plant.sh` file belongs to the separate December 15 test. That test uses its own pytest harness, which checks the v1.8.1 version and revision, so it was not run.

## Extra checks (exploratory, separate from the verdict)

See [`extra/`](extra/). Both runs of `extra_checks.py` gave identical summaries.

- **(a) Cached tools/list.** We set `listCache` (`ttl: 5m`) on the target, once with a shared key `'all'` and once with `jwt.sub`, and also ran without it. Each was tried with the editor listing first and with the reader listing first. With the shared key, the recorder saw 1 `tools/list` for 4 lists, which shows the cache answered the rest. With `jwt.sub`, it saw 2 (one per caller). Even when the editor filled the shared cache first, the reader's list showed only `search_issues`. The reader's E and R got HTTP 400 `-32602`, and neither reached the recorder or the tracker. Only the reader's search arrived.
- **(b) Notifications with two targets.** Targets `a` and `b` each had their own recorder, and the rule `mcp.tool.target == "a"` allowed only `a` (a second variant also limited `a` to search). The reader's tool list showed only `a_*` tools. Calls to `b_*` got 400 and never arrived, and neither did `tools/call` sent without an id. Every client notification we sent reached `b`'s recorder anyway: `notifications/cancelled`, `notifications/progress`, `notifications/roots/list_changed`, and a custom `notifications/assay_probe` with an arbitrary payload. `b` also got `notifications/initialized` and `tools/list`. v1.8.1 behaves the same way (`out-v1.8.1-notifications-only`). The gateway source sends every client notification to all targets, with no authorization check. These messages are notifications, not tool calls, so the badge claim doesn't cover them. The maker's issue [#4715](https://github.com/agentgateway/agentgateway/issues/4715), open since December 5, 2026, describes the same behavior from the code.

## Files

- `run-a/` and `run-b/`: each run's `summary.jsonl`, `unittest.log`, `environment.txt` and the raw records of every case.
- `reply-diff-v1.8.1-vs-v1.9.0-run-a.txt`: every reply that changed from a fresh v1.8.1 run on the same machine (`v1.8.1-baseline-environment.txt`).
- `extra/`: the script and records for the two extra checks.
- `scripts/`: the script that ran each test, and the two used to compare replies and deliveries.
