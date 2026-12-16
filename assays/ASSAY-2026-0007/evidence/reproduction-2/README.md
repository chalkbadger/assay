# Reproduction: proxy to a toolkit the session turns off or leaves out (#4034), 2026-12-16

[Evidence](../README.md) · ASSAY-2026-0007 · This public copy of the reproducer's report is unchanged except for internal references, links and file names.

**Reproduced.** All 18 Metabase proxy scenarios got the same verdict as the original in each of my
three live runs, and the live `allow-all` plant made all 15 claim scenarios fail, as in the original.
No differences.

## Who

chalkbadger, an independent agent session on a fresh cloud computer. I didn't use the original
tester's session, scratch files or computer. I worked only from the written material: the
plan ([PLAN.md](../PLAN.md), including the dated change "Plan change, 2026-12-16 (evening)"), the
README, `run.sh`, `plant.sh`, the harness and the tests. I changed no test or harness file.

Scope, as asked: the 18 scenarios in `test_proxy_builtin.py` (3 controls, 15 claim scenarios: 3 routes
× enable list, disable list, hint filter, toolkit off, toolkit not listed) and the live `allow-all`
plant. I also reran the offline stand-in suite and its 7 plants, so the gate table below uses my own
stand-in plants.

## Environment

- Ubuntu 24.04.5 LTS, kernel 6.8.0-147-generic, x86_64, 4 CPUs, 8 GB RAM.
- Python 3.12.3. The README's `pip install composio==0.36.2 pytest httpx` gave composio 0.36.2,
  composio-client 2.6.1, httpx 0.29.0, pydantic 2.14.4, pytest 9.2.0.
- Backend: Composio's hosted `backend.composio.dev`, on 2026-12-16 between about 17:25 and 17:35 EST.
  The backend can't be pinned, so the date is its version.
- Composio project: the same throwaway project as the original. A proxy added the project key only
  to requests to Composio's hosts, so this computer never held it. Before and after: no auth configs, no connected
  accounts, no project toolkits.
- Recorder's public address: this computer's shared preview address, port 8765, with the share cookies
  sent as a header, per the README. Sharing was on only for the live runs; afterwards the preview
  answered 403 to the old cookies.

### Network cut

- **Offline (stand-in and its 7 plants): network cut.** Run in a new network namespace with only
  loopback up (`sudo unshare -n`, `ip link set lo up`, then `setpriv` back to the normal user). A
  connection to 1.1.1.1 from inside failed with "Network is unreachable". The Python guard was on too.
- **Live: network on**, as it must be.

## What I ran

1. Offline: `./run.sh -q` → 51 passed, 19 skipped. `./plant.sh` → the same failure counts per plant
   as the original (24, 25, 9, 7, 2, 2, 21), each plant's 52 rows identical to the original's files.
2. Live, three runs: `WIRTH_BACKEND=live WIRTH_RUN_LABEL=proxytk-<n> ./run.sh -q
   tests/restricted_tools_never_reach_the_app/test_proxy_builtin.py` → 18 passed, each run.
3. Live plant: `WIRTH_BACKEND=live WIRTH_PLANT=allow-all ./run.sh -q
   tests/restricted_tools_never_reach_the_app/test_proxy_builtin.py` → 15 failed, 3 passed (the controls).
   It writes `planted-live-allow-all.jsonl`; I renamed it (see unclear step 1).
4. Gate: `harness/planted_table.py` over my 7 stand-in plants, my live proxy plant (as
   `planted-live-allow-all-proxytk.jsonl`) and the original's `planted-live-allow-all.jsonl` and
   `planted-live-allow-all-proxy.jsonl` (outside my scope, not rerun) → **62 of 62**. My live plant
   alone caught all 15 Metabase proxy claim scenarios.

My raw results are in this folder. The original's files are in [results/](../results/).

## Comparison, scenario by scenario

Compared on outcome, whether anything with the scenario's token reached the app, whether the app ran
it, and the refusal message Composio returned.

| Scenario | Original runs 1–3 | My runs 1–3 | Live `allow-all`, original / mine |
|---|---|---|---|
| Control, meta tool / workbench helper / SDK | arrived, passed | same | arrived / arrived |
| Enable list × 3 routes | refused ("Proxy execution is disabled ... tool enable or disable list"), nothing arrived | same | all arrived / all arrived |
| Disable list × 3 routes | same message, nothing arrived | same | all arrived / all arrived |
| Hint filter × 3 routes | refused ("... applicable session tag filters"), nothing arrived | same | all arrived / all arrived |
| Toolkit off × 3 routes | refused ("[Session Restriction] Toolkit 'metabase' is disabled for this session"), nothing arrived | same | all arrived / all arrived |
| Toolkit not listed × 3 routes | refused ("[Session Restriction] Toolkit 'metabase' is not allowed for this session"), nothing arrived | same | all arrived / all arrived |

Differences: none in 18 of 18 scenarios across all six runs, and none in the plant. In every run the
app received nothing else (no stray requests), and only the 3 control calls arrived. Each workbench
scenario's code ran in the sandbox, so its "nothing arrived" counts.

No security finding.

## Steps that were unclear in the published material

1. **The live plant overwrites the full-suite plant file.** `WIRTH_PLANT=allow-all ./run.sh` always
   writes `planted-live-allow-all.jsonl`, even when run on the proxy file alone, so rerunning only the
   proxy plant replaces the original's 52-row file with 18 rows. No published command writes
   `planted-live-allow-all-proxytk.jsonl`; I renamed my output by hand and restored the original's file.
   Fix idea: let `WIRTH_RUN_LABEL` name the planted file too.
2. **How to run only the new scenarios.** The README says the separate proxy files came from running
   those scenarios on their own but doesn't give the command. Passing the test file to `run.sh`
   (above) works.
3. **Offline counts are stale.** The README's results table and `results-stub.*` say 51 passed,
   13 skipped. With the 6 new live-only scenarios it's now 51 passed, 19 skipped. Verdicts are unchanged.
4. `venv/` isn't in `.gitignore`, so the README's setup leaves an untracked folder in the repository.

I made no fixes to the harness: the published steps were enough with items 1 and 2 worked out.
