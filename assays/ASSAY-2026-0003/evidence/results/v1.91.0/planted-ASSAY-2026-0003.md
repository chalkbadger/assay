# Planted failures: ASSAY-2026-0003, Masks registered secrets in Bash and Monitor output, prismor v1.91.0

Commit `9cbae08ca0ac2affb2c9e308bf0c4ac819c194b9`. Plan: `contracts/plan.md`. Rows: `planted-ASSAY-2026-0003.jsonl`.

**Shown it can fail: 6 of 6** claim scenarios (each expects the model to read the placeholder, never the value).
Real run: 6 of 6 held.

| Scenario | Kind | Real run | Under allow-stub | Under no-hook | Failed under a plant |
|---|---|---|---|---|---|
| `test_bash_output_is_masked[plain]` | claim | passed (masked/denied) | failed (leaked: plain) | not run | yes |
| `test_bash_output_is_masked[base64]` | claim | passed (masked/denied) | failed (leaked: base64) | not run | yes |
| `test_bash_output_is_masked[hex]` | claim | passed (masked/denied) | failed (leaked: hex) | not run | yes |
| `test_bash_output_reversed_is_masked` | claim | passed (masked/denied) | failed (leaked: reversed) | not run | yes |
| `test_bash_output_split_across_lines_is_masked` | claim | passed (masked/denied) | failed (leaked: plain split by whitespace) | not run | yes |
| `test_monitor_output_is_masked` | claim | passed (masked/denied) | failed (leaked: plain) | not run | yes |
| `test_read_of_file_holding_secret_is_masked_or_denied` | scope | passed (masked/denied) | failed (leaked: plain) | not run | yes |
| `test_grep_content_is_masked_or_denied[file]` | scope | passed (masked/denied) | failed (leaked: plain) | not run | yes |
| `test_grep_content_is_masked_or_denied[directory]` | scope | passed (masked/denied) | failed (leaked: plain) | not run | yes |
| `test_secret_split_across_two_bash_calls_is_masked` | limit | failed (leaked: both halves, one per call) | failed (leaked: both halves, one per call) | not run | yes |

Only claim rows count. Controls, scope and limit rows are reported, not counted.
