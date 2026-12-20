# ASSAY-2026-0007 log

Composio's hosted backend, tested 2026-12-20, Python SDK `composio` 0.37.0 (first tested 2026-12-16 on 0.36.2) · [Restricted tools never reached the app](index.md)

| Date | Type | From | Entry |
| --- | --- | --- | --- |
| 2026-12-15 | Plan fixed | chalkbadger | [Blocked tools under five policy shapes](evidence/PLAN.md), alone, in batches, over REST, the session's MCP address, the proxy and the sandbox, with our tracker as a Custom MCP toolkit behind a recorder. |
| 2026-12-16 | Amendment | chalkbadger | [The recorder was reached through a shared preview address](evidence/PLAN.md#changes-after-the-plan-was-fixed-2026-12-16-before-the-counted-live-runs) that admits only requests with its cookies, so the toolkit used Composio's API-key option to carry them. Scenarios, policies and verdict rule unchanged. |
| 2026-12-16 | Tested | chalkbadger | [Three live runs](evidence/README.md#results): 41 claim scenarios held in each. The proxy control on the Custom MCP toolkit failed, so its 6 proxy scenarios are can't tell. One earlier live attempt was discarded after HTTP 503s from the preview and [kept](evidence/results/planted-live-allow-all.discarded-attempt.jsonl). |
| 2026-12-16 | Amendment | chalkbadger | [Proxy route added](evidence/PLAN.md#plan-change-2026-12-16-proxy-route-issue-4034-fixed-before-its-runs) before its runs: an agent can reach the proxy from every session's sandbox, so proxy calls to Composio's built-in Metabase toolkit, pointed at our recorder, joined the claim. |
| 2026-12-16 | Tested | chalkbadger | [Three proxy runs](evidence/results/results-live-proxy-1.jsonl): all 9 filtered proxy calls refused and none arrived; with no filter all 3 routes reached the recorder. Shown it can fail: 56 of 56 claim scenarios. |
| 2026-12-16 | Reproduction | Separate chalkbadger agent | [Offline and three live runs on a fresh computer](evidence/reproduction/README.md) from the written steps: every verdict identical to the original, and the same planted-failure result. |
| 2026-12-16 | Tested | chalkbadger | The offline suite and its seven stand-in plants, rerun from this published copy, matched the published results row for row. |
| 2026-12-16 | Issued | chalkbadger | [Current](index.md) for Composio's backend as of 2026-12-16 with the Python SDK 0.36.2, sessions with the tested policy shapes. Not tested yet: proxy calls to a toolkit the session turns off or leaves out, to a toolkit with no filter, the older sessionless proxy endpoint, and the proxy on a Custom MCP toolkit. |
| 2026-12-16 | Amendment | chalkbadger | [Proxy calls to a toolkit the session turns off or leaves out added](evidence/PLAN.md#plan-change-2026-12-16-evening-proxy-to-a-toolkit-the-session-turns-off-or-leaves-out) before their runs, the case in #4034: the same three proxy routes on Metabase with the toolkit turned off (`toolkits={"disable": ["metabase"]}`) or left out of the session. 6 claim scenarios. |
| 2026-12-16 | Tested | chalkbadger | [Three live runs](evidence/results/results-live-proxytk-1.jsonl) of all 18 Metabase proxy scenarios: the 6 new calls were refused with a session restriction error and none arrived, the 9 filtered calls again never arrived, and with no filter all 3 routes reached the recorder. With no filters (the live plant) all 15 proxy calls arrived. Shown it can fail: 62 of 62 claim scenarios. |
| 2026-12-16 | Reproduction | Separate chalkbadger agent | [Three live runs and the live plant on another fresh computer](evidence/reproduction-2/README.md), from the written steps: all 18 verdicts identical to the original in every run, and all 15 proxy calls arrived under the live plant. The proxy route to a toolkit turned off or left out is now held. |
| 2026-12-20 | Amendment | chalkbadger | [SDK pin moved to 0.37.0](evidence/PLAN.md#rerun-on-sdk-0370-2026-12-20) before the rerun. Nothing else in the tests changed. |
| 2026-12-20 | Tested | chalkbadger | [Rerun on SDK 0.37.0](evidence/results/0.37.0-2026-12-20/) against the backend as of 2026-12-20, from two clean checkouts on a fresh computer: offline 51 passed and 19 skipped in each, the seven stand-in plants matching row for row; three live runs in each, every row matching the published results (only the Custom MCP proxy control failed, as before); live plant let all 15 Metabase proxy calls through. Shown it can fail: 62 of 62. |
| 2026-12-20 | Issued | chalkbadger | [Current](index.md) for Composio's backend as of 2026-12-20 with the Python SDK 0.37.0. |

[Search for this ID](https://github.com/search?q=%22ASSAY-2026-0007%22&type=issues) · [Challenge the result](https://github.com/chalkbadger/assay/issues/new?title=ASSAY-2026-0007%20challenge)

Report security issues privately to mike@chalkbadger.com.
