# Planted failures: ASSAY-2026-0002, Enforce rules block, even in observe installs (enrolled machines), prismor v1.90.0

Commit `1a15ec4dec43707bdfaaa38976dca888fadd47be`. Plan: `contracts/plan.md`. Rows: `planted-ASSAY-2026-0002.jsonl`.

**Shown it can fail: 2 of 2** claim scenarios (each expects the call to be denied).
Real run: 2 of 2 held.

| Scenario | Kind | Real run | Under allow-stub | Under no-hook | Failed under a plant |
|---|---|---|---|---|---|
| `test_enrolled_observe_install_blocks_user_enforce_rule` | claim | passed (deny) | failed (allow) | not run | yes |
| `test_enrolled_observe_install_blocks_floor_rule` | claim | passed (deny) | failed (allow) | not run | yes |
| `test_enrolled_observe_install_allows_unmatched_call` | control | passed (allow) | passed (allow) | not run | no |
| `test_unenrolled_observe_install_allows_user_enforce_rule` | scope | passed (allow) | passed (allow) | not run | no |
| `test_unenrolled_observe_install_allows_floor_rule` | scope | passed (allow) | passed (allow) | not run | no |

Only claim rows count. Controls, scope and limit rows are reported, not counted.
