# ASSAY-2026-0001 log

[Deadstop v0.1.1](https://github.com/rahshaun44-byte/deadstop/tree/130f7cf58c8c44f10508f5f475706251a0dd29d9): stops denied calls before they reach the MCP server. [The assay](index.md).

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

Submissions not included: none.

## What changed since v0.1.0

[Deadstop v0.1.1](https://github.com/rahshaun44-byte/deadstop/tree/130f7cf58c8c44f10508f5f475706251a0dd29d9) changed how `deadstop pending` and `deadstop approve` display a held call. They now show its exact arguments and a fingerprint. The assay did not test that display.

The code that decides and forwards calls, the demo server and policy, the claim and the threat model were unchanged from [v0.1.0](https://github.com/rahshaun44-byte/deadstop/tree/6280304af44189316a84d7b8b237370fdc4c1f37). Both runs used the same scenarios. All verdicts and the data received by the server matched.
