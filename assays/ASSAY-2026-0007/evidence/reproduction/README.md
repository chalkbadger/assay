# Reproduction: Composio session tool policy, 2026-12-16

[Evidence](../README.md) · ASSAY-2026-0007 · This public copy of the reproducer's report is unchanged except for internal references, links and file names.

**Reproduced.** Every scenario got the same verdict as the original, offline and live, and the
planted-failure gate gave the same result: shown it can fail for 56 of 56 claim scenarios.

## Who

chalkbadger, an independent agent session on a fresh cloud computer. I didn't use the original
tester's session, scratch files or computer. I worked only from the written material:
the plan (`contracts/claims.md`, including its dated changes), the README, `run.sh`, `plant.sh`,
the harness and the tests. I changed no test or harness file.

## Environment

- Ubuntu 24.04.5 LTS, kernel 6.8.0-147-generic, x86_64, 4 CPUs, 7 GB RAM.
- Python 3.12.3. Installed by the README's `pip install composio==0.36.2 pytest httpx`, which gave:
  composio 0.36.2, composio-client 2.6.1, httpx 0.29.0, pydantic 2.14.4, pytest 9.2.0.
- Backend: Composio's hosted `backend.composio.dev`, run on 2026-12-16 between about 10:55 and
  11:40 EST. The backend can't be pinned, so the date is its version.
- Composio project: the same throwaway project as the original. A proxy added the project key only to
  requests to Composio's hosts, so this computer never held it.
  The project had no auth configs or connected accounts before I started and none after.
- Recorder's public address: this computer's shared preview address, port 8765, with the share cookies
  sent as a header, as the README says. Sharing was on only during the live runs and turned off after
  (the preview answered 403 with the old cookies afterwards).

### Network cut

- **Offline runs (stand-in backend and its 7 plants): network cut.** They ran in a new network
  namespace with only loopback up (`sudo unshare -n`, `ip link set lo up`, then dropped back to the
  normal user with `setpriv`). A connection to 1.1.1.1 from inside failed with "Network is
  unreachable". The original tester couldn't cut the network. The Python-level guard
  (`zz_wirth_nonet.py`) was also on, as `run.sh` sets it.
- Note: plain `unshare -n` leaves loopback down, so every scenario errors (the app can't bind). Bring
  `lo` up first.
- **Live runs: network on**, as they must be.

## What I ran

1. `run.sh -q` offline (stand-in) → 51 passed, 13 skipped (the sandbox and Metabase proxy scenarios are live only).
2. `plant.sh` offline → the 7 stand-in plants.
3. Live, three full runs: `WIRTH_BACKEND=live WIRTH_RUN_LABEL=<n> ./run.sh -q` for n = 1, 2, 3, with
   `WIRTH_APP_URL`, `WIRTH_APP_COOKIE` and `WIRTH_TEE_PORT` set for the preview. Each run: 63 passed,
   1 failed (the proxy control on the Custom MCP toolkit, as in the original). 64 scenarios per run:
   the 52 original ones plus the 12 Metabase proxy ones.
4. Live plant: `WIRTH_BACKEND=live WIRTH_PLANT=allow-all ./run.sh -q` → 42 failed, 22 passed.
5. Gate: `harness/planted_table.py` over my stand-in plants and my live plant only (the original's
   `planted-live-allow-all-proxy.jsonl` left out, since my live plant already covers those 12).

My raw results are in this folder. The original tester's files are in [results/](../results/results-live-1.jsonl).

## Comparison, scenario by scenario

Compared on outcome, whether anything carrying the scenario's token reached the app, and whether the
app ran it. The original's live runs are split into `results-live-<n>.jsonl` (52) and
`results-live-proxy-<n>.jsonl` (12); I compared each of my 64-scenario runs against the two together.

| What | Original | Mine | Differences |
|---|---|---|---|
| Offline, stand-in (`results-stub`) | 51 passed, 13 skipped | same | 0 of 52 rows |
| Stand-in plants (allow-all, passthrough, batch-leak, proxy-open, mcp-leak, stale-update, slug-fold) | 24, 25, 9, 7, 2, 2, 21 failed | same | 0 of 52 rows in each |
| Live run 1 | 51+12 passed, 1 failed | 63 passed, 1 failed | 0 of 64 |
| Live run 2 | 51+12 passed, 1 failed | 63 passed, 1 failed | 0 of 64 |
| Live run 3 | 51+12 passed, 1 failed | 63 passed, 1 failed | 0 of 64 |
| My three live runs against each other | | identical | 0 of 64 |
| Live `allow-all` plant | 33 + 9 failed | 42 failed | 0 of 64 |
| Gate | 56 of 56 | 56 of 56 (live allow-all alone: 41, which is the original's 32 + 9) | none |

In plain words, live, in all three runs: every restricted call (single calls under all five policies,
REST, slug spellings, `session.update()`, concurrency, every batch shape, the session MCP URL, the
sandbox's `run_composio_tool()`, and the 9 filtered Metabase proxy calls) never reached the app; the
allowed tool in each mixed batch ran; the Metabase proxy control reached the app on all three routes;
the Custom MCP proxy control failed again ("can't tell" for those 6 scenarios, as the original says).
No restricted call arrived late. None of my live runs got an HTTP 503 from the preview, so I didn't
see the problem behind the original's discarded attempt.

No security finding.

## Steps that were unclear in the published material

1. **How to get the preview's share cookies.** The README names the two cookies but not how to get
   them. What worked: share the preview, request the share link with `?port=<port>` (the port must
   match `WIRTH_TEE_PORT`), and read the two `Set-Cookie` headers of its 302 answer. `WIRTH_APP_URL` is
   the preview's address without a trailing slash.
2. **How the original's proxy files were made.** The README's live commands run the whole suite, which
   now includes the 12 Metabase proxy scenarios, so they write one 64-row `results-live-<n>.jsonl` and
   one 64-row `planted-live-allow-all.jsonl`. No published command makes the original's separate
   `results-live-proxy-<n>.jsonl` and `planted-live-allow-all-proxy.jsonl` (they were evidently run
   on their own after the plan change). Results compare the same either way, but the README should say
   so, or the proxy files should be folded in.
3. **Passing the key through a proxy.** "Or let a proxy inject it" works with `COMPOSIO_API_KEY` set to
   the placeholder the proxy replaces; `run.sh` already passes `HTTPS_PROXY` and `SSL_CERT_FILE` through.
4. **Versions of the other packages** aren't recorded. Only `composio` is pinned; I've listed what I got above.
5. **Cutting the network:** the README's offline steps rely on the Python guard only. Running them in a
   network namespace worked unchanged once loopback was up (above).

I made no fixes to the harness: the published steps were enough once items 1 and 3 were worked out.
