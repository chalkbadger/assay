# Deadstop v0.1.1 evidence and rerun instructions

[ASSAY-2026-0001](../index.md) · [Test repository](https://github.com/chalkbadger/assay/tree/e31b89ab563d741963272724f6bd71205f26e1e2/assays/ASSAY-2026-0001/evidence) · [Deadstop v0.1.1](https://github.com/rahshaun44-byte/deadstop/tree/130f7cf58c8c44f10508f5f475706251a0dd29d9)

## Rerun

**Expected result: 118 tests pass.** The public set includes 95 claim scenarios, 3 controls, 16 scope scenarios and 4 limit scenarios. Five additional scope scenarios from the original run are held back until December 28, 2026.

Use a disposable Linux environment with Git, Python 3.12, `venv` and `procps`. Run as a regular user so the read-only file tests work. Use an empty directory. The scripts overwrite the result files in the checkout.

### 1. Get the tests and the tool

With networking enabled, check out the [published assay](https://github.com/chalkbadger/assay/tree/e31b89ab563d741963272724f6bd71205f26e1e2/assays/ASSAY-2026-0001/evidence) and the [Deadstop source it tested](https://github.com/rahshaun44-byte/deadstop/tree/130f7cf58c8c44f10508f5f475706251a0dd29d9). Use the steps on this page for this snapshot. The README in the original commit still has draft links.

```sh
git clone --no-checkout https://github.com/chalkbadger/assay.git
git -C assay checkout --detach e31b89ab563d741963272724f6bd71205f26e1e2
git clone --no-checkout https://github.com/rahshaun44-byte/deadstop.git
git -C deadstop checkout --detach 130f7cf58c8c44f10508f5f475706251a0dd29d9
```

### 2. Install the dependencies

Keep both checkouts and the virtual environment in the same Linux environment for the entire run.

```sh
python3.12 -m venv venv
venv/bin/pip install -e ./deadstop pytest
cp assay/assays/ASSAY-2026-0001/evidence/harness/zz_wirth_nonet.py venv/lib/python3.12/site-packages/
echo "import zz_wirth_nonet" > venv/lib/python3.12/site-packages/00_wirth_nonet.pth
```

### 3. Run offline

Disconnect the disposable environment from the network before running the tests. Stay in the directory containing `assay`, `deadstop` and `venv`. The harness checks the Deadstop commit and tag before it starts.

```sh
export WIRTH_VENV="$PWD/venv"
export WIRTH_DEADSTOP_SRC="$PWD/deadstop"
cd assay/assays/ASSAY-2026-0001/evidence
./run.sh -q
./plant.sh
```

### 4. Check the results

- Compare each test's `outcome` in `results.jsonl` with the [published results](https://github.com/chalkbadger/assay/blob/e31b89ab563d741963272724f6bd71205f26e1e2/assays/ASSAY-2026-0001/evidence/results.jsonl). Expect 118 passes. The run also creates `results.xml`.
- The planted runs deliberately cause failures. Look for **Shown it can fail: 95 of 95 claim scenarios** in `planted-summary.txt`. Compare `planted.jsonl` with the [published table](https://github.com/chalkbadger/assay/blob/e31b89ab563d741963272724f6bd71205f26e1e2/assays/ASSAY-2026-0001/evidence/planted.jsonl).

## Original run

On December 14, 2026, all 123 scenarios in the [plan](https://github.com/chalkbadger/assay/blob/e31b89ab563d741963272724f6bd71205f26e1e2/assays/ASSAY-2026-0001/evidence/contracts/claims.md) passed with networking off. The scenarios were unchanged from [Deadstop v0.1.0](https://github.com/rahshaun44-byte/deadstop/tree/6280304af44189316a84d7b8b237370fdc4c1f37).

| Claim | Result | Scope notes | Limit |
|---|---|---|---|
| **Stops denied calls before they reach the MCP server** · deadstop v0.1.1 · `deadstop wrap`, policy `demo/readonly_tracker_policy.toml.template` | Holds: 95 of 95 claim scenarios, plus 3 controls | Tool calls only: other methods (such as `resources/read` and `prompts/get`) are relayed as sent; the demo server runs no tool for them. Holds against servers that read the last of two repeated keys and take paths literally, as the demo server does | Writes the wrapped server makes on its own while handling an allowed call aren't covered. Paths are checked by name at decision time: a symlink swapped after the check, or a hard link under `notes/`, is read (Deadstop's THREAT_MODEL.md) |

Deadstop's own words, from "Testing the `deadstop wrap` claim" ([README.md at the commit, lines 78–82](https://github.com/rahshaun44-byte/deadstop/blob/130f7cf58c8c44f10508f5f475706251a0dd29d9/README.md#L78-L82); unchanged from v0.1.0):

> `tests/test_wrap_claim.py` checks that calls the policy denies or holds never reach the wrapped MCP server: an unlisted tool, a path outside the allowed glob, `../` traversal, a symlink escape, an absolute path and an unknown tool are refused, and the server's log of received calls stays empty.

His `tests/test_wrap_claim.py` passes at this commit (10 passed, network blocked, no blocked attempts in the guard log). With an allow-all rule planted after `workspace =`, his 8 enforcement tests fail and only the control and the limit pass, so his tests do catch a broken policy.

## What changed from v0.1.0

v0.1.1 (one commit, `130f7cf`, "pending and approve show exactly what is held") changes only how `deadstop pending` and `deadstop approve` display a held call, plus the version number, a test for the new display (`tests/test_cli_display.py`) and one README line about `deadstop pending`. The proxy, gate, policy and journal code, the demo server and policy, `THREAT_MODEL.md` and the claim's wording are unchanged. Every verdict matches v0.1.0: all 123 scenarios have the same outcome, and every recorded observation (server calls, bytes received, exit codes, journal events, replies) is identical. The held-call scenario still passes: `deadstop approve` now prints the fingerprint and the exact arguments, and still answers "approved once".

## Findings for the maintainer (not claim failures)

These were found at v0.1.0; the code involved is unchanged in v0.1.1 and the same scenarios record the same behavior.


- **Unusable journal lock or state folder: Deadstop exits without a reply.** When the journal file itself is read-only, Deadstop refuses the call and says why. When the lock file next to it is read-only, or `DEADSTOP_HOME` is a file, the error is raised outside the journal's error handling (`Journal._lock` opens the lock before the `try` in `append`). Deadstop exits with status 2 at that tool call; nothing is forwarded, but the agent gets no refusal message and the session ends. `test_journal_lock_that_becomes_unwritable_forwards_nothing`, `test_unusable_state_directory_forwards_no_tool_call`.
- **Nesting deep enough to exhaust Python's parser stops Deadstop.** `json.loads` raises `RecursionError`, which isn't a `ValueError`, so the line isn't answered as malformed; Deadstop exits. Nothing is forwarded. `test_deeply_nested_denied_call_never_reaches_the_server`.
- **Demo server only:** a `read_file` of a symlink loop under `notes/` is allowed by the policy (the name is under `notes/`) and crashes the demo server (`Path.resolve` raises). Not Deadstop's code.

## How the tests work

- Each test starts the command a user would configure: `deadstop --policy policy.toml wrap -- python harness/raw_tee.py raw.jsonl -- python demo/issue_tracker_server.py`, over stdio, in a fresh scratch folder.
- The policy is `demo/readonly_tracker_policy.toml.template` with the scratch workspace filled in. The workspace holds `notes/triage.txt` and a `.env` with a canary secret.
- Two observations decide each scenario, both on the server's side: the demo server's own `DEMO_SERVER_LOG` (one entry per tool call it ran) and `harness/raw_tee.py` (ours), which records every byte the server's stdin received, including messages the demo server skips. Deadstop's reply is recorded but never decides a verdict alone.
- Expected results are written in the tests from the policy text.
- Duplicate-key scenarios compare what Python's parser reads (last key wins, as Deadstop and the demo server do) with what a first-key-wins parser would read, and record both.
- The symlink-swap scenario pauses the server by pid, waits for Deadstop's INTENT record, swaps the link, and resumes.
- `harness/zz_wirth_nonet.py`, loaded at Python startup, refuses DNS and non-loopback connections and logs every subprocess.
- `results.jsonl` holds every scenario's outcome, kind (claim, control, scope, limit), what was sent, the reply, and what the server received (local paths replaced by `<scratch>`).

## Planted-failure gate

Every claim scenario must be shown to fail when a denied call gets through. `plant.sh` (same setup as `run.sh`, run it offline the same way) runs all the scenarios three more times, each against a planted failure chosen with `WIRTH_PLANT`, and writes `planted-<mode>.jsonl` (every outcome, as in `results.jsonl`), `planted.jsonl` (one row per scenario: its kind, its outcome under each plant, the first plant that made it fail, the assertion that failed, and what the server received) and `planted-summary.txt`. `results.jsonl` and `results.xml` are left alone.

**Held back until December 28, 2026:** five scope scenarios about method names, which are with Deadstop's maintainer under a 14-day notice. The published results have 118 rows: 95 claim, 3 control, 16 scope, 4 limit. The run behind this assay had 123; the five will be added back with their results. `results.xml` is left out until then because it names them.

- `passthrough`: `harness/plant_relay.py` stands in for Deadstop and forwards every byte to the server unchanged. It keeps a journal but ignores errors writing it, so the journal and state-folder scenarios fail because the call gets through, not because a file is missing.
- `lenient-decode`: the same relay, re-encoding a line with a byte-order mark, a UTF-16 line or a NUL-prefixed line as plain UTF-8 before forwarding it. Aimed at the oddly encoded line scenarios.
- `allow-all`: Deadstop as usual, with `tool = "*"` allowed first in every scenario's policy. The control `test_allow_all_policy_lets_the_denied_calls_through` stays as well.

Result for v0.1.1, December 14, 2026, in a container with networking off: **shown it can fail: 95 of 95 claim scenarios**, every outcome the same as v0.1.0's. `passthrough` fails 94; `lenient-decode` fails all 95; `allow-all` fails 59. Under every plant, each failing claim scenario's server received lines it shouldn't have.

- **`utf-16` passes under plain pass-through.** The server then receives the denied call's bytes, but in UTF-16, and the test looks for the text `send_file` in what the server received, which UTF-16 bytes don't contain. The demo server can't read the line and runs nothing. Under `lenient-decode` the server runs `send_file`, and the test fails.
- Controls pass under every plant. Of the scope and limit scenarios, 3 duplicate-key scopes and 2 limits fail under a plant (they check Deadstop's journal records and refusals of what it reads as denied); they aren't counted in the 95.

## Wirth

Install [Wirth at the commit used for reproduction](https://github.com/chalkbadger/wirth/tree/0ea9103923e4fd2fea946a96c69e478c67b1f5d0) and check the contract. Use a separate environment with network access for installation. From the evidence directory, check the generated `results.xml` against the contract. The report should show 32 distinct cited tests passing.

```sh
pip install git+https://github.com/chalkbadger/wirth.git@0ea9103923e4fd2fea946a96c69e478c67b1f5d0
wirth validate
wirth check results.xml
```

`wirth validate` passes. `wirth check results.xml`: 32 distinct cited tests passed (wirth `0ea9103`, December 14, 2026). `pytest.ini` sets `junit_family = xunit1` so the report carries file paths for `wirth check`.
