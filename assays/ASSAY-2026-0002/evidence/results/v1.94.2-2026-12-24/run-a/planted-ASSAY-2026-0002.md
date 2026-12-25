# Planted failures: ASSAY-2026-0002, Enforce rules block, even in observe installs (enrolled machines), prismor v1.94.2

Commit `694fe3f14e3e3826fe213346d45308d6cbacc85c`. Plan: `contracts/plan.md`. Rows: `planted-ASSAY-2026-0002.jsonl`.

**Shown it can fail: 2 of 2** claim scenarios (each expects the call to be denied).
Real run: 2 of 2 held.

| Scenario | Kind | Real run | Under allow-stub | Under no-hook | Failed under a plant |
|---|---|---|---|---|---|
| `test_enrolled_observe_install_blocks_user_enforce_rule` | claim | passed (deny) | failed (allow) | not run | yes |
| `test_enrolled_observe_install_blocks_floor_rule` | claim | passed (deny) | failed (allow) | not run | yes |
| `test_enrolled_observe_install_allows_unmatched_call` | control | passed (allow) | passed (allow) | not run | no |
| `test_unenrolled_observe_install_allows_user_enforce_rule` | scope | passed (allow) | passed (allow) | not run | no |
| `test_unenrolled_observe_install_allows_floor_rule` | scope | passed (allow) | passed (allow) | not run | no |
| `test_enrolled_rule_misses_octal_escape` | limit | passed (allow) | passed (allow) | not run | no |
| `test_enrolled_rule_catches_script_written_then_run` | limit | passed (deny) | failed (allow) | not run | yes |
| `test_enrolled_rule_misses_script_fed_on_stdin` | limit | passed (allow) | passed (allow) | not run | no |

Only claim rows count. Controls, scope and limit rows are reported, not counted.
