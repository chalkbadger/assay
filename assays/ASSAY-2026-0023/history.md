# ASSAY-2026-0023 log

[OpenShell v0.1.15](https://github.com/ai-openshell/openshell/tree/8805a42d91ce1eb1f11c4a5ec88f86d38c96e0bf), Docker on Linux: registered keys reach only approved sites. [The assay](index.md).

| Date | Type | From | Entry |
|---|---|---|---|
| 2026-12-30 | Trial | chalkbadger | Runs to build the test. They showed no failure and aren't counted |
| 2026-12-30 | Plan fixed | chalkbadger | [The plan](evidence/PLAN.md) and the test, committed before the runs that count |
| 2026-12-30 | Tested | chalkbadger | v0.1.15 (commit `8805a42`): the key reached no unapproved address in three fresh sandboxes. Broken setups let it out in 21 of the test's 35 attempts, and the test caught each one. The other 14 can't tell |
| 2026-12-30 | Correction | chalkbadger (separate agent) | The second tester found three ways the judge could pass a bad run. None had happened. Fixed; judging the saved logs again gave the same verdicts ([details](evidence/PLAN.md#changes-after-the-plan-was-fixed)) |
| 2026-12-30 | Reproduction | chalkbadger (separate agent) | Every verdict matched in two full runs on a fresh computer ([record](evidence/reproduction/REPRODUCTION.md)) |
| 2026-12-30 | Decision | chalkbadger | The badge says "sites". The plan also covered paths on an approved site. That part is outside the badge while we give the maker notice of a finding about it |
| 2026-12-30 | Issued | chalkbadger | Current, on v0.1.15 |

Submissions not included: none.
