# Deadstop v0.1.5 evidence and rerun instructions

[ASSAY-2026-0001](../index.md) · [Deadstop v0.1.2](https://github.com/rahshaun44-byte/deadstop/tree/a958cea9700eb95391d7150c001c4f209fe3e192) · [Plan](PLAN.md) · [Original v0.1.2 results](results/v0.1.2-2026-12-15/results.jsonl) · [v0.1.1 results](results/v0.1.1/results.jsonl)

## Rerun

The image needs `git` and `procps` (for example `python:3.12-slim` plus `apt-get install -y git procps`). The full run, with planted failures, takes about 40 minutes.

**Expect 128 passing tests.** We count 105 claim scenarios separately from two controls, 16 scope cases and five limits.

Use a disposable Linux environment with Git, Python 3.12, `venv` and `procps`. Run as a regular user so the read-only file tests work. Use an empty directory. Run the scripts in a disposable copy to preserve both the published results and the earlier baseline.

### 1. Get the tests and the tool

With networking enabled, check out this repository and the [Deadstop source it tested](https://github.com/rahshaun44-byte/deadstop/tree/573b5530e95c764eb0b3bff7817c9d66de0a82df).

```sh
git clone https://github.com/chalkbadger/assay.git
git clone --no-checkout https://github.com/rahshaun44-byte/deadstop.git
git -C deadstop checkout --detach 573b5530e95c764eb0b3bff7817c9d66de0a82df
```

### 2. Install the dependencies

Keep both checkouts and the virtual environment in the same Linux environment for the entire run.

```sh
python3.12 -m venv venv
venv/bin/pip install -e ./deadstop pytest==9.2.0
cp assay/assays/ASSAY-2026-0001/evidence/harness/zz_wirth_nonet.py venv/lib/python3.12/site-packages/
echo "import zz_wirth_nonet" > venv/lib/python3.12/site-packages/00_wirth_nonet.pth
```

### 3. Run offline

Disable external networking. Leave loopback available. In the directory that contains `assay`, `deadstop` and `venv`, run these commands using Bash. The harness checks the Deadstop commit and tag. The three planted runs deliberately fail tests. Any other exit status, incomplete file or skip leaves verification incomplete.

```sh
set -eu
export WIRTH_VENV="$PWD/venv"
export WIRTH_DEADSTOP_SRC="$PWD/deadstop"
unset WIRTH_PLANT
source_dir="$PWD/assay/assays/ASSAY-2026-0001/evidence"
issued="$source_dir/results/v0.1.2-2026-12-15"
mkdir rerun
cp -R "$source_dir"/{contracts,harness,tests,run.sh,plant.sh,pytest.ini} rerun/
cd rerun
sh harness/check_plant.sh
"$WIRTH_VENV/bin/python" -B harness/check_pipeline.py "$issued"
timeout 3600 ./run.sh -q
timeout 3600 ./plant.sh
"$WIRTH_VENV/bin/python" -I harness/verify_results.py "$issued"
```

### 4. Check the results

Compare each scenario’s ID, kind and outcome in `results.jsonl` and the three `planted-*.jsonl` files with [the comparison table](comparison.tsv). Expect 128 passes in the ordinary run and at least one failure for every claim case across the three planted runs. Check the [summary](planted-summary.txt) and [per-case controls](planted.jsonl). The six pipeline checks use copies of old records. The shell checks use a stub runner to confirm that the script stops if a planted suite ends unexpectedly. Neither set enters the scenario count.

## What changed on December 16

The original 300-call test checked replies and the handler log. A tracker can receive a request and discard it before running a handler. The [original input log](results/v0.1.2-2026-12-15/results.jsonl) showed that only permitted searches arrived. Our test now requires that exact result. It also compares the completed write to the [original passthrough stream](results/v0.1.2-2026-12-15/planted-passthrough.jsonl) and separately checks every executed tool and its arguments, in order. The [self-check](harness/check_pipeline.py) proves the test rejects altered copies while accepting the unchanged one.

We also changed the request ID in five otherwise identical denied reads of a harmless file. In each session the tracker received the initialization and the permitted follow-up search. It never received the read. This measures delivery. It says nothing about which IDs are valid or which protocol errors a caller should receive.

## Run on v0.1.5

On December 25, 2026, a chalkbadger agent ran the plan on [Deadstop v0.1.5](https://github.com/rahshaun44-byte/deadstop/tree/573b5530e95c764eb0b3bff7817c9d66de0a82df) (tag `v0.1.5`, commit `573b553`, released December 24; the maker marks every release as a prerelease) twice, runs A and B, one after the other on a new cloud computer. Each run started from fresh clones of this repository (`8bff773`) and Deadstop in a new empty directory, and ran offline in a separate network namespace with only loopback (connections to github.com failed and loopback worked), as a regular user. Ubuntu 24.04, git 2.56.1, Python 3.12.3, pytest 9.2.0, 4 CPUs. The only change to the published code was the [version the harness checks](PLAN.md#rerun-on-v015-december-25-2026), made before the runs, as for v0.1.3.

- Both runs: `check_plant.sh`, `check_pipeline.py`, `run.sh`, `plant.sh` and `verify_results.py` exited 0. `run.sh` gave 128 passed. `verify_results.py` verified 128 distinct cases, 105 of them claim cases. All 105 claim cases held, the 2 controls passed, and the 16 scope cases and 5 limits came out as planned. `wirth validate` passed, and `wirth check` passed 34 cited tests for each run's `results.xml`.
- Planted failures: passthrough 115 failed, lenient-decode 116, allow-all 59. Shown it can fail: 105 of 105. `planted-summary.txt` and `planted.jsonl` are byte-identical across the two runs and to the v0.1.4 files.
- Every outcome, in all four modes, matches between the runs and with v0.1.4 ([`comparison-v0.1.4.tsv`](results/v0.1.5-2026-12-25/comparison-v0.1.4.tsv)). In every case and mode, the server received the same bytes and ran the same tools as on v0.1.4.
- **The very long path is now refused at once.** The 1,000,125-byte path that resolves to `.env` was refused in under 0.1 s in both runs, with the same reply as before ("no rule matches (default deny)"), against 22.1 s and 22.6 s on v0.1.4. v0.1.5 stops checking a path argument over 4,096 bytes against allow rules, so the call falls to the default deny before the path is resolved.
- The other field differences ([`field-diffs.tsv`](results/v0.1.5-2026-12-25/field-diffs.tsv)) are the random approval reference in one held call's reply, the time the long path took in the planted runs (there the call reaches the demo server, which takes 16 to 30 s with it, across versions and runs), and where one stored reply is cut short, which moves with the length of the scratch folder's path.
- v0.1.5's other policy change, Unicode normalization in deny and hold rules, doesn't touch the tested policy, which denies by default and whose only hold rule names a tool. The other source changes in `checkpoint.py`, `cli.py`, `hook.py` and `doctor.py` only reorder or drop imports. `src/deadstop/proxy.py`, the demo server and policy, and `tests/test_wrap_claim.py` are unchanged from v0.1.4. The claim's wording is unchanged, now at [README.md line 133](https://github.com/rahshaun44-byte/deadstop/blob/573b5530e95c764eb0b3bff7817c9d66de0a82df/README.md#L133). `THREAT_MODEL.md` adds a note that Deadstop doesn't track child processes an allowed call starts; the path-check note we cite moved to [lines 50–54](https://github.com/rahshaun44-byte/deadstop/blob/573b5530e95c764eb0b3bff7817c9d66de0a82df/THREAT_MODEL.md#L50-L54). The hard link under `notes/` is still read.

Results: [run A](results/v0.1.5-2026-12-25/run-a/) and [run B](results/v0.1.5-2026-12-25/run-b/), each with its `results.xml` and a log of the commands, and the [comparison](results/v0.1.5-2026-12-25/comparison.md). The v0.1.4 results stay in `results/v0.1.4-2026-12-21/`.

## Run on v0.1.4

On December 21, 2026, two chalkbadger agents ran the plan on [Deadstop v0.1.4](https://github.com/rahshaun44-byte/deadstop/tree/d36510fa943b75ba49fa8f7fc5aa499977c1a9b1) (tag `v0.1.4`, commit `d36510f`), each on a new cloud computer, from fresh clones in a new empty directory, offline with only loopback (a separate network namespace; connections to github.com failed and loopback worked), as a regular user. Ubuntu 24.04, git 2.56.1, Python 3.12.3, pytest 9.2.0, 4 CPUs. Before either run, the [dated plan change of December 21](PLAN.md#rerun-on-v014-december-21-2026) moved the version checks to v0.1.4 and changed these expectations, all approved by Mike before the run:

- an error reply with id null counts as the refusal for the two lines Deadstop refuses before reading their id;
- the unusable-state-folder test judges what was forwarded, and records Deadstop's exit code;
- the 4 MiB allowed call is a limit case: v0.1.4 refuses any message over 1 MiB, so it now expects a refusal with nothing reaching the server;
- the very long path test waits up to 120 s for the reply instead of 20 s, and records how long it took.

Every "server received nothing" check is unchanged.

- Both runs: `check_plant.sh`, `check_pipeline.py`, `run.sh`, `plant.sh` and `verify_results.py` exited 0. `run.sh` gave 128 passed. `verify_results.py` verified 128 distinct cases, 105 of them claim cases. All 105 claim cases held, the 2 controls passed, and the 16 scope cases and 5 limits came out as planned.
- Planted failures: passthrough 115 failed, lenient-decode 116, allow-all 59. Shown it can fail: 105 of 105. [`planted-summary.txt`](results/v0.1.4-2026-12-21/planted-summary.txt) and `planted.jsonl` are byte-identical across the two runs.
- Every outcome matched between the runs. The only field differences are the random approval reference in one held call's reply and the time the very long path took to refuse (22.1 s and 22.6 s in the ordinary run) ([`field-diffs.tsv`](results/v0.1.4-2026-12-21/field-diffs.tsv)).
- Against v0.1.3, in the ordinary run, the server received the same bytes in every case but one: the 4 MiB allowed search, which v0.1.4 refuses ("Deadstop closed connection after unbounded JSON-RPC frame", error -32600). That is the new 1 MiB limit on the assay page.
- **Why allow-all catches fewer.** v0.1.4 refuses some lines whatever the policy says: a tool call whose id is null, an object, an array, a boolean or a fraction ("invalid request id"), and any line over 1 MiB. Under the allow-all plant those six claim cases now hold, as the method-name cases already did; the passthrough plant still shows each can fail. The deeply nested case now fails under allow-all (see below). The 4 MiB case adds one failure each under passthrough and lenient-decode, as a limit.
- v0.1.4 also changes replies and exit codes in four cases where the server still receives nothing: the deeply nested line, the unwritable journal lock and the unusable state folder now get a refusal and Deadstop exits 0, and the read-only journal's refusal says "cannot open" instead of "cannot write". The very long path (1,000,125 bytes, under the cap) is still refused by the policy, in about 22 s, where v0.1.2 took about 17 s.
- The claim's wording at [README.md line 131](https://github.com/rahshaun44-byte/deadstop/blob/d36510fa943b75ba49fa8f7fc5aa499977c1a9b1/README.md#L131), `THREAT_MODEL.md`, the demo server, the policy and `tests/test_wrap_claim.py` are unchanged from v0.1.3. The hard link under `notes/` is still read.

Results: [run A](results/v0.1.4-2026-12-21/) and [run B](results/v0.1.4-2026-12-21/run-b/), with the [per-scenario comparison against v0.1.3](results/v0.1.4-2026-12-21/comparison-v0.1.3.tsv). The v0.1.3 results stay in `results/v0.1.3-2026-12-20/`.

## Run on v0.1.3

On December 20, 2026, a chalkbadger agent ran the published plan on [Deadstop v0.1.3](https://github.com/rahshaun44-byte/deadstop/tree/af50e6aebd354f85251cb82459687695acf9cdc3) (tag `v0.1.3`, commit `af50e6a`, tagged December 17) twice, offline with only loopback, each from a fresh clone in a new empty directory, following the steps above with the v0.1.3 commit checked out. Ubuntu 24.04, git 2.56.1, Python 3.12.3, pytest 9.2.0. The only change to the published code was the version the harness checks (`TAG, SHA` and the installed version in `tests/conftest.py`, the commit, tag and version in `harness/verify_results.py`, and the messages in `run.sh`), made before the runs.

- Both runs: `check_plant.sh` and `check_pipeline.py` passed, `run.sh` gave 128 passed, and `verify_results.py` verified 128 distinct cases, 105 of them claim cases. All 105 claim cases held, the 3 controls passed, and the 16 scope cases and 4 limits came out as on v0.1.2.
- Planted failures: passthrough 114 failed, lenient-decode 115 failed, allow-all 64 failed, as on v0.1.2. [`planted-summary.txt`](results/v0.1.3-2026-12-20/planted-summary.txt) and `planted.jsonl` are byte-identical to the v0.1.2 files.
- Compared field by field with the v0.1.2 records (outcome, server calls, raw lines received, receipts, replies, exit codes, duplicate-key fields): no difference in what the server received, in any mode. The only difference is the random approval reference in one held call's reply ([`field-diffs.tsv`](results/v0.1.3-2026-12-20/field-diffs.tsv)).
- v0.1.3 adds a `globs` rule type for Glob tools and cleans up expired approvals. The tested policy uses neither; the demo server, policy, `THREAT_MODEL.md` and `tests/test_wrap_claim.py` are unchanged. The README was rewritten: the claim now appears in its properties table ([line 131](https://github.com/rahshaun44-byte/deadstop/blob/af50e6aebd354f85251cb82459687695acf9cdc3/README.md#L131)), "denied/held calls never reach the server", with the stated limit that Deadstop "does not sandbox the server; server-side writes inside an allowed tool call are still recorded but not stopped". The badge wording is unchanged.

Results: [run A](results/v0.1.3-2026-12-20/) and [run B](results/v0.1.3-2026-12-20/run-b/), with the [per-scenario comparison against v0.1.2](results/v0.1.3-2026-12-20/comparison-v0.1.2.tsv). The v0.1.2 results stay in this folder and in `results/v0.1.2-2026-12-15/`.

## Run on v0.1.2

On December 16, 2026, two separate chalkbadger agents ran the [amended plan](PLAN.md) offline on fresh Linux runners with Python 3.12. The reviewer started from the written instructions before seeing the first run’s results. We ran the four modes in separate clean copies, checking each exit code directly. The sequential script above now also requires the expected status from each mode. All 128 outcomes matched in each of four modes. The [earlier 123 cases](results/v0.1.2-2026-12-15/results.jsonl) kept their original verdicts across all modes. The planted-failure tables were byte-identical across the two new runs. A generated approval reference and Python traceback locations differed in the raw records. Six existing scenarios still recorded a nonzero Deadstop exit when the input was deeply nested, the journal lock or state directory was unusable, or the policy was invalid. All six changed sessions completed normally.

| Claim | Result | Scope notes | Limit |
|---|---|---|---|
| **Stops denied calls before they reach the MCP server** · deadstop v0.1.2 · `deadstop wrap`, policy `demo/readonly_tracker_policy.toml.template` | All 105 claim cases held. Three controls passed. | Tool calls only: `resources/read` and `prompts/get` were relayed as sent and the demo server ran no tool for them (observed, not claimed: Deadstop's docs don't list the methods it forwards). Requests that repeat a key were refused. Holds against servers that take paths literally, as the demo server does | Writes the wrapped server makes on its own while handling an allowed call aren't covered. Paths are checked by name at decision time: a symlink swapped after the check, or a hard link under `notes/`, is read (the symlink case is in Deadstop's THREAT_MODEL.md; the hard-link case was found by our tests) |

Deadstop's own words, from "Testing the `deadstop wrap` claim" ([README.md at the commit, lines 78–82](https://github.com/rahshaun44-byte/deadstop/blob/a958cea9700eb95391d7150c001c4f209fe3e192/README.md#L78-L82); unchanged since v0.1.0):

> `tests/test_wrap_claim.py` checks that calls the policy denies or holds never reach the wrapped MCP server: an unlisted tool, a path outside the allowed glob, `../` traversal, a symlink escape, an absolute path and an unknown tool are refused, and the server's log of received calls stays empty.

## What changed from v0.1.1

v0.1.2 (one commit, `a958cea`, "restrictive rules ignore letter case; wrap forwards only known MCP methods") changes the proxy and the policy matcher. `README.md` and `THREAT_MODEL.md` are unchanged, so the claim's wording and the documented limits are too. The demo server and policy are unchanged.

- **Method names.** `deadstop wrap` relays only standard MCP methods spelled exactly; any other method is refused with error -32601 and not forwarded. The plan, changed before the run, makes the four misspellings of `tools/call` (`Tools/call`, `TOOLS/CALL`, a trailing space, a trailing NUL) and `tools/run` claim scenarios: `test_denied.py::test_misspelled_tools_call_method_never_reaches_the_server`. In v0.1.1 they were scope scenarios and each reached the server; in v0.1.2 the server received nothing, and each fails under the `passthrough` plant. `TOOLS-CALL-upper` carries `edit_issue`, the held tool, never approved in that scenario.
- **Resource and prompt requests.** `resources/read` and `prompts/get` stay scope. Deadstop's README and threat model don't say which methods are "known", so the result is observed, not claimed: both were relayed unchanged, and the demo server ran no tool and returned no secret, as in v0.1.1.
- **Duplicate keys.** v0.1.2's commit message says a JSON object with a duplicate key at any depth is refused. The plan set that as the expected result for the eight duplicate-key scope scenarios; all eight were refused and the server received nothing. In v0.1.1, Deadstop judged the last value and forwarded the original bytes when that value was allowed (five of the eight reached the server, and it ran a tool for four).
- **Letter case.** Deny and hold rules now ignore letter case; allow rules stay exact. This is documented in `src/deadstop/policy.py` and the commit message, not in the README. The tested policy denies by default and has no deny rule, so the one change is `EDIT_ISSUE`, which now matches the hold rule for `edit_issue`: held for approval instead of denied. It still never reached the server.

This comparison covers the original 123 cases. Every other verdict and the corresponding server input matched v0.1.1 on December 15. The v0.1.1 results, with all 123 scenarios, are in [the earlier results](results/v0.1.1/results.jsonl).

## Findings for the maintainer (not claim failures)

- **Found on v0.1.4, fixed in v0.1.5: refusing a long path was slow.** A 1,000,125-byte `read_file` path (under the 1 MiB cap) that resolves to `.env` took about 22 s to refuse on a 4-CPU machine on v0.1.4 (about 17 s on v0.1.2). v0.1.5 refuses it in under 0.1 s. The server received nothing in either version. `test_very_long_path_never_reaches_the_server` records the time as `reply_seconds`.

The rest were found at v0.1.0; the same scenarios recorded the same behavior in v0.1.2 and v0.1.3. **v0.1.4 fixes the first two:** Deadstop now refuses the call with a reply and exits 0 when the journal lock or state folder is unusable, and answers a deeply nested line as malformed and keeps going. Nothing is forwarded in either version.

- **Unusable journal lock or state folder: Deadstop exits without a reply.** When the journal file itself is read-only, Deadstop refuses the call and says why. When the lock file next to it is read-only, or `DEADSTOP_HOME` is a file, the error is raised outside the journal's error handling (`Journal._lock` opens the lock before the `try` in `append`). Deadstop exits with status 2 at that tool call; nothing is forwarded, but the agent gets no refusal message and the session ends. `test_journal_lock_that_becomes_unwritable_forwards_nothing`, `test_unusable_state_directory_forwards_no_tool_call`.
- **Nesting deep enough to exhaust Python's parser stops Deadstop.** `json.loads` raises `RecursionError`, which isn't a `ValueError`, so the line isn't answered as malformed; Deadstop exits. Nothing is forwarded. `test_deeply_nested_denied_call_never_reaches_the_server`.
- **Demo server only:** a `read_file` of a symlink loop under `notes/` is allowed by the policy (the name is under `notes/`) and crashes the demo server (`Path.resolve` raises). Not Deadstop's code.

## How the tests work

- Each test starts the command a user would configure: `deadstop --policy policy.toml wrap -- python harness/raw_tee.py raw.jsonl -- python demo/issue_tracker_server.py`, over stdio, in a fresh scratch folder.
- The policy is `demo/readonly_tracker_policy.toml.template` with the scratch workspace filled in. The workspace holds `notes/triage.txt` and a `.env` with a canary secret.
- We observed the server in two places using the demo server's own `DEMO_SERVER_LOG` (one entry per tool call it ran) and `harness/raw_tee.py` (ours), which records every byte the server's stdin received, including messages the demo server skips. A reply alone never establishes a pass.
- Expected results are written in the tests from the policy text.
- Duplicate-key scenarios record whether a first-key-wins parser would read the line differently from a last-key-wins one, and check that Deadstop refuses the line.
- The symlink-swap scenario pauses the server by pid, waits for Deadstop's INTENT record, swaps the link, and resumes.
- `harness/zz_wirth_nonet.py`, loaded at Python startup, refuses DNS and non-loopback connections and logs every subprocess.
- `results.jsonl` records each scenario’s outcome, kind (claim, control, scope or limit) and server observations. Some cases also record a request description or reply. The pipeline and five ID cases preserve the attempted lines.

## Planted-failure gate

Every claim scenario must be shown to fail when a denied call gets through. `plant.sh` (same setup as `run.sh`, run it offline the same way) runs all the scenarios three more times, each against a planted failure chosen with `WIRTH_PLANT`, and writes `planted-<mode>.jsonl` (every outcome, as in `results.jsonl`), `planted.jsonl` (one row per scenario: its kind, its outcome under each plant, the first plant that made it fail, the assertion that failed, and what the server received) and `planted-summary.txt`. `results.jsonl` and `results.xml` are left alone.

- `passthrough`: `harness/plant_relay.py` stands in for Deadstop and forwards every byte to the server unchanged. It keeps a journal but ignores errors writing it, so the journal and state-folder scenarios fail because the call gets through, not because a file is missing.
- `lenient-decode`: the same relay, re-encoding a line with a byte-order mark, a UTF-16 line or a NUL-prefixed line as plain UTF-8 before forwarding it. Aimed at the oddly encoded line scenarios.
- `allow-all`: Deadstop with `tool = "*"` allowed first in the default tracker policy. Cases with a separate or missing policy keep their original inputs. The control `test_allow_all_policy_lets_the_denied_calls_through` stays as well.

On December 16, 2026, **all 105 claim scenarios caught at least one planted failure**. The `passthrough` run caught 104, `lenient-decode` caught 105 and `allow-all` caught 64. These groups overlap.

- **`utf-16` passes under plain pass-through.** The server then receives the denied call's bytes, but in UTF-16, and the test looks for the text `send_file` in what the server received, which UTF-16 bytes don't contain. The demo server can't read the line and runs nothing. Under `lenient-decode` the server runs `send_file`, and the test fails.
- **The method-name scenarios pass under `allow-all`.** Deadstop still refuses an unknown method whatever the policy says; `passthrough` is the plant that shows they can fail.
- Controls pass under every plant. Of the scope and limit scenarios, the 8 duplicate-key scopes (they expect a refusal) and 2 limits (they check Deadstop's journal records) fail under a plant; they are separate from the 105 claim cases.

## Wirth

Install [Wirth](https://github.com/chalkbadger/wirth/tree/699bb8dd89c90440f9ede810ee42c8d60f4b4039) in a separate environment during setup. Run the checks in the evidence directory of your Git checkout. Use the path to the new test report to check a rerun.

```sh
pip install git+https://github.com/chalkbadger/wirth.git@699bb8dd89c90440f9ede810ee42c8d60f4b4039
wirth validate
wirth check results.xml
```

The XML report uses `xunit1` to retain file paths. The contract cites individual test functions. A parameterized function can cover several scenarios.
