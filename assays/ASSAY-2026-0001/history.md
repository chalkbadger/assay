# ASSAY-2026-0001 log

Deadstop v0.1.1: stops denied calls before they reach the MCP server. [The assay](index.md).

| Date | Type | From | Entry |
|---|---|---|---|
| 2026-12-13 | Tested | chalkbadger | v0.1.0 (commit `6280304`): 123 of 123 held |
| 2026-12-14 | Reproduction | chalkbadger (separate agent) | v0.1.0 rerun from the published steps, in a container with networking off: all 123 verdicts identical |
| 2026-12-14 | Correction | chalkbadger | The reproduction showed 36 claim scenarios had no control. Planted failures added; 95 of 95 now shown to fail. Limits we found ourselves are now marked as ours, and the hard-link case is no longer credited to Deadstop's threat model |
| 2026-12-14 | Tested | chalkbadger | v0.1.1 (commit `130f7cf`), from the plan committed first: 123 of 123 held, 95 of 95 shown to fail, identical to v0.1.0 |
| 2026-12-14 | Reproduction | chalkbadger (separate agent) | v0.1.1 rerun from the published steps, in a container with networking off: all 123 verdicts identical, planted-failure table byte-identical. It found four places where the page said more than the run showed; fixed before publishing |
| 2026-12-14 | Held back | chalkbadger | One finding about method names sent privately to the maintainer, with five scope scenarios. Notice ends 2026-12-28 |
| 2026-12-14 | Issued | chalkbadger | Current |

Submissions not included: none.
