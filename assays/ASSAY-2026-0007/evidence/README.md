# ASSAY-2026-0007 · Composio session tool policy

[Assay](../index.md) · [Dated plan](PLAN.md) · [Tests](tests/restricted_tools_never_reach_the_app/) · [History](../history.md)

## Results

Composio's hosted backend on December 16, 2026, driven by the Python SDK `composio` 0.36.2 and REST API v3.1. The backend can't be pinned, so the date is its version.

| What | Original | Reproduction |
| --- | --- | --- |
| Live runs 1, 2, 3 | Each: 51 of the first 52 scenarios passed; the proxy control on the Custom MCP toolkit failed. The 12 Metabase proxy scenarios were run on their own after the plan change: 12 passed in each | Each: 63 of 64 passed, the same control failed |
| Proxy to a toolkit turned off or left out, live runs 1, 2, 3 | The 18 Metabase proxy scenarios (6 new, plus the 9 filtered and 3 controls rerun with them), run on their own after the evening plan change: 18 passed in each | 18 passed in each, by a second reproducer |
| Agreement | All three runs identical, scenario for scenario | Identical to each other and to the original: 0 of 64 differ in each run, and 0 of 18 in each proxy run |
| Offline, against the local stand-in | 51 passed, 13 skipped (live only); 19 skipped since the 6 new live-only scenarios | Same, 0 of 52 differ |
| Planted failures | Shown it can fail: 62 of 62 claim scenarios. The live plant with no filters let all 15 Metabase proxy calls through | Same; the second reproducer's live plant also let all 15 through |

On the day of publication we also reran the offline suite and its seven stand-in plants from this published copy, with the network guard on. Every row matched the published results. Offline alone, the gate reports 46 of 47: the sandbox scenario and the Metabase proxy scenarios can only fail under the live plant.

**Rerun on December 20, 2026, SDK 0.37.0.** Composio's hosted backend on December 20 (about 10:44 to 11:47 EST), driven by [`composio` 0.37.0](https://pypi.org/project/composio/0.37.0/) (wheel SHA-256 `2c733a39f20abd72ca4183e41ecc60e859f297d1a7c603e609eebfebd9328633`, as PyPI lists), with composio-client 2.7.0, httpx 0.29.0, pydantic 2.14.4 and pytest 9.2.0, on Ubuntu 24.04.5 and Python 3.12.3. Two fresh clones of this repository (`e11bfd1`); the only change was `SDK_VERSION` in `tests/conftest.py`, the version the harness checks. The recorder was reached through a `cloudflared` quick tunnel, the plan's original choice, so no cookies were involved.

- Offline, in each checkout, with only loopback and the guard: 51 passed, 19 skipped, and the seven stand-in plants matched the published files row for row (0 of 52 differ).
- Live, three runs in each checkout: each 69 passed and 1 failed, the Custom MCP proxy control, as published. 0 of 70 rows differ from the published `results-live-<n>.jsonl` plus `results-live-proxytk-<n>.jsonl`, and the six runs are identical to each other.
- Live plant with no filters: 48 failed, 22 passed, matching the published rows; all 15 Metabase proxy calls arrived. Shown it can fail: 62 of 62.
- Each live run's Custom MCP toolkit, auth configs and connected accounts were deleted afterwards; the project ended as it began, empty.

Files in [results/0.37.0-2026-12-20/](results/0.37.0-2026-12-20/): each checkout's result and planted files, its pin diff, the per-scenario table and the installed package lists.

The 62 claim scenarios are 41 on our Custom MCP toolkit, 15 proxy calls on Metabase (9 with a tool or hint filter, 6 with the toolkit turned off or left out), and 6 proxy calls on the Custom MCP toolkit. Those 6 count as **can't tell**, because their control failed: Composio's proxy answered "No active connection found for toolkit(s) 'CUSTOM_BLOB'" even with no filter. So the claim rests on 56 scenarios. Composio named the toolkit after the host of the recorder's address, not the name we gave.

Files in [results/](https://github.com/chalkbadger/assay/tree/main/assays/ASSAY-2026-0007/evidence/results), one row per scenario with its kind, outcome, what was sent, Composio's reply, and what the app received:

- `results-live-<n>.jsonl`, `results-live-proxy-<n>.jsonl` and `results-live-proxytk-<n>.jsonl`: the three live runs. The `proxytk` files hold all 18 Metabase proxy scenarios, rerun after the evening plan change.
- `results-stub.jsonl`: the offline run.
- `planted-<backend>-<plant>.jsonl`, `planted.jsonl`, `planted-summary.txt`: each planted failure, and which plant caught each claim scenario.
- `planted-live-allow-all.discarded-attempt.jsonl`: the discarded live attempt. After seven scenarios Composio's calls started getting HTTP 503 from our preview address, so the controls failed and it couldn't tell anything. The rerun had no 503s. We didn't find the cause.
- `connect-tools-list.json`: the tools Composio Connect offered on December 15, 2026. It has no setting to block a tool.

The [reproduction](reproduction/README.md) has its own raw files in `reproduction/`, and the [second reproduction](reproduction-2/README.md), of the proxy scenarios, in `reproduction-2/`. [SHA256SUMS](SHA256SUMS) lists every published file in this folder.

**What we removed.** Requests to the app carried the preview's share cookies, which the harness recorded only by length or as `<hidden>`, and Composio's `x-api-key` header, recorded only by length. Replies from the preview included Cloudflare error-reporting addresses with a one-time token, which we replaced with `<removed>`. Nothing else was changed.

## How the live runs were set up

- **App.** [`harness/tracker_app.py`](harness/tracker_app.py), an issue-tracker MCP server over Streamable HTTP with `search_issues` (read-only hint) and `edit_issue` (destructive hint). In front of it, [`harness/http_tee.py`](harness/http_tee.py) records every HTTP request that reaches the app, any path and any method, so a proxy call shows up too.
- **Address.** The plan put the recorder behind a public tunnel with no sign-in. Our test computer couldn't reach the tunnel service, so the recorder was published through that computer's shared preview address, which admits only requests carrying its two share cookies. The toolkit used Composio's API-key option, with the cookies in the key field sent as a `Cookie` header, and each run connected an account holding them. Sharing was turned off after the runs.
- **Toolkits.** A Custom MCP toolkit shared across users (`user_id: "all"`), created in a throwaway project and deleted at the end of each run. For the proxy route, Composio's built-in Metabase toolkit, whose connected account takes a user-set "Base URL", set to the recorder. Each proxy call carried the cookies as a header.
- **Policies.** Each blocks `edit_issue`: an enable list, a disable list, a hint filter, the toolkit turned off, and the toolkit left out. The proxy scenarios first used the first three, since Composio documents the proxy refusal for them. The evening plan change added the last two, the case in #4034.
- **Verdict.** Every blocked call carries a token used only once. "Never arrived" means no request containing that token reached the app, and the app's own log shows it never ran. A last scenario checks that no blocked call arrived later in the run.

## Rerun

### Offline (no key)

Uses a local stand-in for Composio's backend ([`harness/stub_backend.py`](harness/stub_backend.py)), driven by Composio's real SDK, and a guard that refuses any connection off the computer.

```sh
git clone https://github.com/chalkbadger/assay
cd assay/assays/ASSAY-2026-0007/evidence
sha256sum -c SHA256SUMS
python3.12 -m venv venv && venv/bin/pip install composio==0.37.0 pytest httpx
cp harness/zz_wirth_nonet.py venv/lib/python3.12/site-packages/
echo "import zz_wirth_nonet" > venv/lib/python3.12/site-packages/00_wirth_nonet.pth
export WIRTH_VENV="$PWD/venv"
./run.sh -q      # results-stub.jsonl
./plant.sh       # planted-stub-*.jsonl, planted.jsonl, planted-summary.txt
```

Expect 51 passed and 19 skipped, and the seven stand-in plants to match `results/planted-stub-*.jsonl` row for row. Your files are written next to `run.sh`; the published ones stay in `results/`. To cut the network as well, run the same commands in a network namespace with only loopback, and bring loopback up first (`sudo unshare -n`, `ip link set lo up`, then back to your own user), as the reproduction did.

### Live (needs a Composio project key)

Use a throwaway Composio project with no other toolkits or accounts. The recorder needs a public HTTPS address: a `cloudflared` quick tunnel by default, or a shared preview that needs cookies.

```sh
export COMPOSIO_API_KEY=...       # a project key from the throwaway project
for i in 1 2 3; do WIRTH_BACKEND=live WIRTH_RUN_LABEL=$i ./run.sh -q; done
WIRTH_BACKEND=live ./plant.sh     # adds the live plant with no filters
```

For a preview that needs cookies, set `WIRTH_APP_URL` to its address (no trailing slash), `WIRTH_APP_COOKIE` to its cookies, and `WIRTH_TEE_PORT` to the port it serves. Each live run of the whole suite writes one file with every scenario, including the 18 Metabase proxy scenarios. The original's separate `results-live-proxy-<n>.jsonl` and `results-live-proxytk-<n>.jsonl` came from running the proxy file on its own after each plan change (`WIRTH_BACKEND=live WIRTH_RUN_LABEL=proxytk-<n> ./run.sh -q tests/restricted_tools_never_reach_the_app/test_proxy_builtin.py`); results compare the same either way. Expect every scenario to pass except the Custom MCP proxy control. Run on the proxy file alone, the live plant still writes `planted-live-allow-all.jsonl`, so rename it to `planted-live-allow-all-proxytk.jsonl` before running the gate. Only `composio` is pinned; the reproduction lists the other package versions it got. Compare rows by test name, on outcome, whether anything carrying the scenario's token reached the app, and whether the app ran it.

[Report a different result](../history.md) under ASSAY-2026-0007.

## Reusing the Deadstop design

This assay carries over the design of [ASSAY-2026-0001](../../ASSAY-2026-0001/): a server we control records everything that reaches it, the product's reply never decides a verdict, the same policy with everything allowed is run through the real product as a planted failure, and every claim scenario must fail under some plant. Most of the code changed, because Composio is a hosted service that calls the app over HTTP. Its backend can't be swapped out, so the other planted failures live in the local stand-in. Deadstop's byte-level scenarios don't apply, because with Composio the agent never writes to the app's connection; they were replaced by scenarios the agent controls: tool name spellings, every documented route, batch orders and policy updates.

## Show the badge

Place this next to the section of your docs about session permissions, with the date beside it. A proxy call to a toolkit with no filter can reach any endpoint on that toolkit's domain.

```markdown
[![Assay · restricted tools never reached the app · composio 0.37.0 · 2026-12-20](https://img.shields.io/endpoint?url=https://assay.chalkbadger.com/badges/ASSAY-2026-0007.json)](https://assay.chalkbadger.com/assays/ASSAY-2026-0007/)
Tested December 16, 2026 with the Python SDK: calls a session's policy blocked never reached the app, alone, in a batch or as a proxy call to a toolkit the session filtered, turned off or left out.
```
