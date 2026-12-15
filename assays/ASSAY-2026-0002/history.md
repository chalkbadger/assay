# ASSAY-2026-0002 log

[Prismor v1.91.0](https://github.com/PrismorSec/prismor/tree/9cbae08ca0ac2affb2c9e308bf0c4ac819c194b9): enforce rules block, even in observe installs, on enrolled machines, in Claude Code. [The assay](index.md).

| Date | Type | From | Entry |
|---|---|---|---|
| 2026-12-11 | Tested | chalkbadger | [v1.89.0](https://github.com/PrismorSec/prismor/tree/v1.89.0) (commit `b9b224e`), as an early draft in an older format: 5 of 5 held. Not issued |
| 2026-12-14 | Tested | chalkbadger | v1.90.0 (commit [`1a15ec4`](https://github.com/PrismorSec/prismor/commit/1a15ec4dec43707bdfaaa38976dca888fadd47be)) retest of the same scenarios: 5 of 5 held. Not issued |
| 2026-12-15 | Plan fixed | chalkbadger | [Plan](evidence/contracts/plan.md) committed before any run: 2 claim scenarios, 1 control, 2 scope (machine not enrolled), the setup and the user question |
| 2026-12-15 | Tested | chalkbadger | v1.90.0 from the plan, in a container with networking off: 2 of 2 claim scenarios held, the control and both scope scenarios as planned. Shown it can fail: 2 of 2. Run twice; all verdicts and the planted-failure table identical |
| 2026-12-15 | Reproduction | chalkbadger (separate agent) | Rerun from the published steps, in a container with networking off: all 5 verdicts identical, planted-failure table byte-identical. It also corrected the rerun steps (compare the saved real run, `plant.sh` exits 0, plan path, scrubbed paths) and how this page describes enrollment; fixed |
| 2026-12-15 | Setup change | chalkbadger | After the reproduction: each machine now uses Prismor's default home, with its own HOME and observe install, as a user's machine would. Scope and scenarios unchanged; rerun offline, all 5 verdicts and the planted-failure rows identical. [Dated in the plan](evidence/contracts/plan.md#changes-after-the-plan-was-fixed) |
| 2026-12-15 | Held back | chalkbadger | One finding related to enrollment sent privately to the maintainer under their security policy |
| 2026-12-15 | Issued | chalkbadger | Current |
| 2026-12-15 | Toolmaker response | Prismor (Arnav Gupta) | The README and docs/disabling-prismor.md no longer say "regardless". Since v1.91.0 they state that an observe install on an unenrolled machine blocks nothing, with a table of what blocks on which install ([PR #1268](https://github.com/PrismorSec/prismor/pull/1268), after [issue #1252](https://github.com/PrismorSec/prismor/issues/1252)). Prismor's tests now check the hook's verdict. This assay still covers v1.90.0; the badge stays as issued |
| 2026-12-15 | Tested | chalkbadger | v1.91.0 (commit [`9cbae08`](https://github.com/PrismorSec/prismor/commit/9cbae08ca0ac2affb2c9e308bf0c4ac819c194b9)), same committed plan with only the version pin moved, in a container with networking off: 2 of 2 claim scenarios held, the control and both scope scenarios as planned. All 5 verdicts identical to v1.90.0; planted-failure table byte-identical except for the commit named. Shown it can fail: 2 of 2. Run twice; identical. v1.90.0 results kept under `evidence/results/v1.90.0/`. **Reproduced by: Pending.** Prismor's v1.91.0 README now carries the enrollment condition in its own words, so the badge wording matches Prismor's text and the earlier "regardless" narrowing reason no longer applies |
| 2026-12-15 | Reproduction | chalkbadger (separate agent, no prior context) | v1.91.0 rerun from the published steps, in a container with networking off: 5 of 5 identical, planted-failure table byte-identical. It found the rerun script still defaulted to v1.90.0, a code citation pointing at a comment, a missing limit (an org can pin an agent to observe) and test notes that still quoted the old README; fixed |

Submissions not included: none.
