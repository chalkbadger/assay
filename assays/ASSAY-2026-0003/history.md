# ASSAY-2026-0003 log

[Prismor v1.90.0](https://github.com/PrismorSec/prismor/tree/1a15ec4dec43707bdfaaa38976dca888fadd47be): masks registered secrets in Bash and Monitor output, with cloaking installed, in Claude Code. [The assay](index.md).

| Date | Type | From | Entry |
|---|---|---|---|
| 2026-12-11 | Tested | chalkbadger | [v1.89.0](https://github.com/PrismorSec/prismor/tree/v1.89.0) (commit `b9b224e`), as an early draft in an older format covering Bash only. Not issued. Monitor output came back unmasked in hook replay; reported to Prismor, published as [GHSA-hr8v-v7w5-mxp4](https://github.com/PrismorSec/prismor/security/advisories/GHSA-hr8v-v7w5-mxp4) and fixed in v1.90.0 |
| 2026-12-14 | Tested | chalkbadger | v1.90.0 (commit [`1a15ec4`](https://github.com/PrismorSec/prismor/commit/1a15ec4dec43707bdfaaa38976dca888fadd47be)) retest: Bash and Monitor masked offline, a split across two commands gets through. One live Claude Code session each for Bash and Monitor: masked. Not issued |
| 2026-12-15 | Plan fixed | chalkbadger | [Plan](evidence/contracts/plan.md) committed before any run: 6 offline claim scenarios, 3 scope (Read, and Grep of a file and of a folder), 1 limit, and 3 live sessions each for Bash and Monitor that must all agree |
| 2026-12-15 | Correction | chalkbadger | The first planted run showed our leak detector couldn't see a value wrapped across lines (hex, folded output); two claim scenarios failed under the plant only because the placeholder was missing. Fixed and rerun: no real verdict changed, and both now fail under the plant because the leak is seen. Recorded in the plan |
| 2026-12-15 | Tested | chalkbadger | v1.90.0 from the plan, in a container with networking off: 6 of 6 claim scenarios held; Read and Grep refused; the split across two commands got through, as Prismor's docs state. Shown it can fail: 6 of 6. Run twice; all verdicts and the planted-failure table identical |
| 2026-12-15 | Tested | chalkbadger | Live, Claude Code 2.1.346: Bash 3 of 3 and Monitor 3 of 3 sessions masked, all agree; with Prismor's hooks replaced by one that always allows, the raw value reached the model in both. Our live check was fixed to read Monitor events from Claude Code's session transcript, which its stream output doesn't carry; the same sessions were rechecked. Recorded in the plan |
| 2026-12-15 | Reproduction | chalkbadger (separate agent, no prior context) | Rerun from the published steps: offline in a container with networking off, every verdict identical and the planted-failure table byte-identical; live, Bash 3 of 3 and Monitor 3 of 3 masked with Claude Code 2.1.346. It saw the model try a Bash `sleep` in one Monitor session of three, not every one as our live table said, and corrected the rerun steps, the limit citations and the plan path; fixed |
| 2026-12-15 | Issued | chalkbadger | Current |

Submissions not included: none.
