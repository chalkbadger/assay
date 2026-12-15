# ASSAY-2026-0001 log

[Deadstop v0.1.2](https://github.com/rahshaun44-byte/deadstop/tree/a958cea9700eb95391d7150c001c4f209fe3e192): stops denied calls before they reach the MCP server. [The assay](index.md).

| Date | Type | From | Entry |
|---|---|---|---|
| 2026-12-13 | Tested | chalkbadger | [v0.1.0](https://github.com/rahshaun44-byte/deadstop/tree/6280304af44189316a84d7b8b237370fdc4c1f37) (commit [`6280304`](https://github.com/rahshaun44-byte/deadstop/commit/6280304af44189316a84d7b8b237370fdc4c1f37)): 123 of 123 held |
| 2026-12-14 | Reproduction | chalkbadger (separate agent) | v0.1.0 rerun from the published steps, in a container with networking off: all 123 verdicts identical |
| 2026-12-14 | Correction | chalkbadger | The reproduction showed 36 claim scenarios had no control. Planted failures added; 95 of 95 now shown to fail. Limits we found ourselves are now marked as ours, and the hard-link case is no longer credited to Deadstop's threat model |
| 2026-12-14 | Tested | chalkbadger | [v0.1.1](https://github.com/rahshaun44-byte/deadstop/tree/130f7cf58c8c44f10508f5f475706251a0dd29d9) (commit [`130f7cf`](https://github.com/rahshaun44-byte/deadstop/commit/130f7cf58c8c44f10508f5f475706251a0dd29d9)), from the plan committed first: 123 of 123 held, 95 of 95 shown to fail, identical to v0.1.0 |
| 2026-12-14 | Reproduction | chalkbadger (separate agent) | v0.1.1 rerun from the published steps, in a container with networking off: all 123 verdicts identical, planted-failure table byte-identical. It found four places where the page said more than the run showed; fixed before publishing |
| 2026-12-14 | Held back | chalkbadger | One finding about method names held back from publication, with five scope scenarios |
| 2026-12-14 | Issued | chalkbadger | Current |
| 2026-12-15 | Clarified | chalkbadger | The held-back finding was sent to the maintainer today; its notice ends 2026-12-29. "Where the control ends" now says the tests ran on Linux and a case-insensitive disk (the macOS default) wasn't tested, and that Deadstop's separate Claude Code hook isn't covered here and has its own assay in progress. Result unchanged |
| 2026-12-15 | Finding | chalkbadger | Method names, found 2026-12-14 and reported privately to the maintainer 2026-12-15: in v0.1.1, a request whose method was a misspelled `tools/call` (`Tools/call`, `TOOLS/CALL`, a trailing space or NUL) or `tools/run`, carrying a denied tool, reached the server unchecked. The demo server ran no tool for them; a server that reads method names loosely would have. Fixed in v0.1.2. The five scenarios held back on 2026-12-14 are now published, with their v0.1.1 results |
| 2026-12-15 | Tested | chalkbadger | [v0.1.2](https://github.com/rahshaun44-byte/deadstop/tree/a958cea9700eb95391d7150c001c4f209fe3e192) (commit [`a958cea`](https://github.com/rahshaun44-byte/deadstop/commit/a958cea9700eb95391d7150c001c4f209fe3e192)), from a plan change committed before the run: the five method-name scenarios became claim scenarios (the server receives nothing), resource and prompt requests stay scope as observed, not claimed, and the duplicate-key scope scenarios now expect a refusal, as v0.1.2's commit message says. In a container with networking off: 123 of 123 as planned (100 claim, 3 control, 16 scope, 4 limit). Shown it can fail: 100 of 100. Every other verdict matches v0.1.1. Run twice; identical. v0.1.1 results kept under `evidence/results/v0.1.1/`. **Reproduced by: Pending** |
| 2026-12-15 | Reproduction | chalkbadger (separate agent, no prior context) | v0.1.2 rerun from the published steps, offline with networking off: 123 of 123, every verdict identical, planted-failure table byte-identical. It found the hard-link limit credited to Deadstop's threat model again, two phrases that said more than the run showed, and the method-name results still listed as a limit; fixed |
| 2026-12-15 | Issued | chalkbadger | Current, on v0.1.2 |
| 2026-12-15 | Toolmaker response | Deadstop (Rahshaun Chambers) | Fixed the method-name finding in v0.1.2: `deadstop wrap` now relays only standard MCP methods spelled exactly, refuses anything else with -32601 and drops unknown notifications; a server's own custom methods are refused too. While fixing it, found a related gap himself: a JSON object with a duplicate key could be read differently by a server than by Deadstop, so v0.1.2 refuses duplicate keys at any depth, and lines that aren't JSON objects. On the process: publishing what held first and inviting a response afterwards "is fine with me, as long as anything that gets around a control keeps coming privately first" |


## What changed since v0.1.0

[Deadstop v0.1.1](https://github.com/rahshaun44-byte/deadstop/tree/130f7cf58c8c44f10508f5f475706251a0dd29d9) changed how `deadstop pending` and `deadstop approve` display a held call. They now show its exact arguments and a fingerprint. The assay did not test that display.

The code that decides and forwards calls, the demo server and policy, the claim and the threat model were unchanged from [v0.1.0](https://github.com/rahshaun44-byte/deadstop/tree/6280304af44189316a84d7b8b237370fdc4c1f37). Both runs used the same scenarios. All verdicts and the data received by the server matched.

## What changed since v0.1.1

[Deadstop v0.1.2](https://github.com/rahshaun44-byte/deadstop/tree/a958cea9700eb95391d7150c001c4f209fe3e192) changed two things the assay covers. `deadstop wrap` now forwards only standard MCP methods spelled exactly, and refuses any other method and any request that repeats a key. Deny and hold rules now ignore letter case; allow rules don't. Its README and threat model are unchanged, including the claim.

The tested policy denies by default and has no deny rule, so the letter-case change shows in one scenario: a call to `EDIT_ISSUE` is now held for approval instead of denied. It still never reached the server. A call that repeats a key is now refused; in v0.1.1, Deadstop judged the last value and forwarded the call when that value was allowed. Every other verdict, and everything the server received, matched v0.1.1.

Submissions not included: none.
