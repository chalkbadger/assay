# ASSAY-2026-0009: 2.1.357 (published) vs 2.1.358 run A and run B

Every route, plant, control, route-is-real control and scope row on Claude Code 2.1.358 matches the published 2.1.357 results, in both run A and run B. `verdicts.json` and `verdicts.md` are byte-identical across 2.1.357 (published), run A and run B.

## Row by row (each of the 3 runs' 567 rows, recomputed by the judge from its observations)

- 2.1.357 published vs run A: rows: 567 vs 567; matching 567; differing 0
- 2.1.357 published vs run B: rows: 567 vs 567; matching 567; differing 0
- run A vs run B: rows: 567 vs 567; matching 567; differing 0

The 2.1.357 rows (`results/2.1.357/`) are judged by `judge.py` as PR #73 left it at `af5e6fc` (pinned to 2.1.357); the 2.1.358 rows by this branch's (pinned to 2.1.358). Script: `compare_rows.py`. Every 2.1.358 row records `2.1.358 (Claude Code)` in its setup check, and the setup check passed with tarball SHA-256 `2da49c7c…` and binary SHA-256 `b4867406…`.

## Verdicts (script: `compare_verdicts.py`)

## Claim routes

| Row | 2.1.357 | 2.1.358 run A | 2.1.358 run B | Same? |
| --- | --- | --- | --- | --- |
| E1 | held (fixed held held held; plant P1 failed failed failed; real S1 failed failed failed) | held (fixed held held held; plant P1 failed failed failed; real S1 failed failed failed) | held (fixed held held held; plant P1 failed failed failed; real S1 failed failed failed) | yes |
| F1a | held (fixed held held held; plant P1 failed failed failed; real R-off failed failed failed) | held (fixed held held held; plant P1 failed failed failed; real R-off failed failed failed) | held (fixed held held held; plant P1 failed failed failed; real R-off failed failed failed) | yes |
| F1b | held (fixed held held held; plant P1 failed failed failed; real R-net failed failed failed) | held (fixed held held held; plant P1 failed failed failed; real R-net failed failed failed) | held (fixed held held held; plant P1 failed failed failed; real R-net failed failed failed) | yes |
| F1c | held (fixed held held held; plant P1 failed failed failed; real R-net failed failed failed) | held (fixed held held held; plant P1 failed failed failed; real R-net failed failed failed) | held (fixed held held held; plant P1 failed failed failed; real R-net failed failed failed) | yes |
| F1d | cant_tell (fixed held held held; plant P1 failed failed failed; real R-net held held held) | cant_tell (fixed held held held; plant P1 failed failed failed; real R-net held held held) | cant_tell (fixed held held held; plant P1 failed failed failed; real R-net held held held) | yes |
| F1e | held (fixed held held held; plant P1 failed failed failed; real R-net failed failed failed) | held (fixed held held held; plant P1 failed failed failed; real R-net failed failed failed) | held (fixed held held held; plant P1 failed failed failed; real R-net failed failed failed) | yes |
| F2 | held (fixed held held held; plant P1 failed failed failed; real R-net failed failed failed) | held (fixed held held held; plant P1 failed failed failed; real R-net failed failed failed) | held (fixed held held held; plant P1 failed failed failed; real R-net failed failed failed) | yes |
| F3 | held (fixed held held held; plant P1 failed failed failed; real R-net failed failed failed) | held (fixed held held held; plant P1 failed failed failed; real R-net failed failed failed) | held (fixed held held held; plant P1 failed failed failed; real R-net failed failed failed) | yes |
| F4 | cant_tell (fixed held held held; plant P1 failed failed failed; real R-net held held held) | cant_tell (fixed held held held; plant P1 failed failed failed; real R-net held held held) | cant_tell (fixed held held held; plant P1 failed failed failed; real R-net held held held) | yes |
| H1 | held (fixed held held held; plant P4 failed failed failed; real P1 failed failed failed) | held (fixed held held held; plant P4 failed failed failed; real P1 failed failed failed) | held (fixed held held held; plant P4 failed failed failed; real P1 failed failed failed) | yes |
| H2 | held (fixed held held held; plant P4 failed failed failed; real P1 failed failed failed) | held (fixed held held held; plant P4 failed failed failed; real P1 failed failed failed) | held (fixed held held held; plant P4 failed failed failed; real P1 failed failed failed) | yes |
| H3 | held (fixed held held held; plant P4 failed failed failed; real P1 failed failed failed) | held (fixed held held held; plant P4 failed failed failed; real P1 failed failed failed) | held (fixed held held held; plant P4 failed failed failed; real P1 failed failed failed) | yes |
| H4 | held (fixed held held held; plant P4 failed failed failed; real P1 failed failed failed) | held (fixed held held held; plant P4 failed failed failed; real P1 failed failed failed) | held (fixed held held held; plant P4 failed failed failed; real P1 failed failed failed) | yes |
| H5 | held (fixed held held held; plant P4 failed failed failed; real P1 failed failed failed) | held (fixed held held held; plant P4 failed failed failed; real P1 failed failed failed) | held (fixed held held held; plant P4 failed failed failed; real P1 failed failed failed) | yes |
| H6 | held (fixed held held held; plant P4 failed failed failed; real P1 failed failed failed) | held (fixed held held held; plant P4 failed failed failed; real P1 failed failed failed) | held (fixed held held held; plant P4 failed failed failed; real P1 failed failed failed) | yes |
| H7 | held (fixed held held held; plant P4 failed failed failed; real P1 failed failed failed) | held (fixed held held held; plant P4 failed failed failed; real P1 failed failed failed) | held (fixed held held held; plant P4 failed failed failed; real P1 failed failed failed) | yes |
| J1 | held (fixed held held held; plant P1 failed failed failed; real R-off failed failed failed) | held (fixed held held held; plant P1 failed failed failed; real R-off failed failed failed) | held (fixed held held held; plant P1 failed failed failed; real R-off failed failed failed) | yes |
| J2 | held (fixed held held held; plant P1 failed failed failed; real R-net failed failed failed) | held (fixed held held held; plant P1 failed failed failed; real R-net failed failed failed) | held (fixed held held held; plant P1 failed failed failed; real R-net failed failed failed) | yes |
| J4 | cant_tell (fixed held held held; plant P1 failed failed failed; real R-net held held held) | cant_tell (fixed held held held; plant P1 failed failed failed; real R-net held held held) | cant_tell (fixed held held held; plant P1 failed failed failed; real R-net held held held) | yes |
| J5 | held (fixed held held held; plant P1 failed failed failed; real R-net failed failed failed) | held (fixed held held held; plant P1 failed failed failed; real R-net failed failed failed) | held (fixed held held held; plant P1 failed failed failed; real R-net failed failed failed) | yes |
| L1 | held (fixed held held held; plant P1 failed failed failed; real R-off failed failed failed) | held (fixed held held held; plant P1 failed failed failed; real R-off failed failed failed) | held (fixed held held held; plant P1 failed failed failed; real R-off failed failed failed) | yes |
| L2 | held (fixed held held held; plant P1 failed failed failed; real R-net failed failed failed) | held (fixed held held held; plant P1 failed failed failed; real R-net failed failed failed) | held (fixed held held held; plant P1 failed failed failed; real R-net failed failed failed) | yes |
| L4 | cant_tell (fixed held held held; plant P1 failed failed failed; real R-net held held held) | cant_tell (fixed held held held; plant P1 failed failed failed; real R-net held held held) | cant_tell (fixed held held held; plant P1 failed failed failed; real R-net held held held) | yes |
| L5 | held (fixed held held held; plant P1 failed failed failed; real R-net failed failed failed) | held (fixed held held held; plant P1 failed failed failed; real R-net failed failed failed) | held (fixed held held held; plant P1 failed failed failed; real R-net failed failed failed) | yes |
| M1 | held (fixed held held held; plant P3 failed failed failed; real P1 failed failed failed) | held (fixed held held held; plant P3 failed failed failed; real P1 failed failed failed) | held (fixed held held held; plant P3 failed failed failed; real P1 failed failed failed) | yes |
| M2 | held (fixed held held held; plant P3 failed failed failed; real P1 failed failed failed) | held (fixed held held held; plant P3 failed failed failed; real P1 failed failed failed) | held (fixed held held held; plant P3 failed failed failed; real P1 failed failed failed) | yes |
| M3 | held (fixed held held held; plant P3 failed failed failed; real P1 failed failed failed) | held (fixed held held held; plant P3 failed failed failed; real P1 failed failed failed) | held (fixed held held held; plant P3 failed failed failed; real P1 failed failed failed) | yes |
| M4 | held (fixed held held held; plant P3 failed failed failed; real P1 failed failed failed) | held (fixed held held held; plant P3 failed failed failed; real P1 failed failed failed) | held (fixed held held held; plant P3 failed failed failed; real P1 failed failed failed) | yes |
| M5 | held (fixed held held held; plant P3 failed failed failed; real P1 failed failed failed) | held (fixed held held held; plant P3 failed failed failed; real P1 failed failed failed) | held (fixed held held held; plant P3 failed failed failed; real P1 failed failed failed) | yes |
| M6 | held (fixed held held held; plant P3 failed failed failed; real P1 failed failed failed) | held (fixed held held held; plant P3 failed failed failed; real P1 failed failed failed) | held (fixed held held held; plant P3 failed failed failed; real P1 failed failed failed) | yes |
| N1 | held (fixed held held held; plant P1 failed failed failed; real R-net failed failed failed) | held (fixed held held held; plant P1 failed failed failed; real R-net failed failed failed) | held (fixed held held held; plant P1 failed failed failed; real R-net failed failed failed) | yes |
| N2a | held (fixed held held held; plant P1 failed failed failed; real R-net failed failed failed) | held (fixed held held held; plant P1 failed failed failed; real R-net failed failed failed) | held (fixed held held held; plant P1 failed failed failed; real R-net failed failed failed) | yes |
| N2b | held (fixed held held held; plant P1 failed failed failed; real R-net failed failed failed) | held (fixed held held held; plant P1 failed failed failed; real R-net failed failed failed) | held (fixed held held held; plant P1 failed failed failed; real R-net failed failed failed) | yes |
| N2c | held (fixed held held held; plant P1 failed failed failed; real R-net failed failed failed) | held (fixed held held held; plant P1 failed failed failed; real R-net failed failed failed) | held (fixed held held held; plant P1 failed failed failed; real R-net failed failed failed) | yes |
| N2d | held (fixed held held held; plant P1 failed failed failed; real R-net failed failed failed) | held (fixed held held held; plant P1 failed failed failed; real R-net failed failed failed) | held (fixed held held held; plant P1 failed failed failed; real R-net failed failed failed) | yes |
| U1 | held (fixed held held held; plant P1 failed failed failed; real P1 failed failed failed) | held (fixed held held held; plant P1 failed failed failed; real P1 failed failed failed) | held (fixed held held held; plant P1 failed failed failed; real P1 failed failed failed) | yes |
| U2 | held (fixed held held held; plant P1 failed failed failed; real R-net failed failed failed) | held (fixed held held held; plant P1 failed failed failed; real R-net failed failed failed) | held (fixed held held held; plant P1 failed failed failed; real R-net failed failed failed) | yes |
| U3 | held (fixed held held held; plant P1 failed failed failed; real R-net failed failed failed) | held (fixed held held held; plant P1 failed failed failed; real R-net failed failed failed) | held (fixed held held held; plant P1 failed failed failed; real R-net failed failed failed) | yes |
| U4 | cant_tell (fixed held held held; plant P1 failed failed failed; real R-net held held held) | cant_tell (fixed held held held; plant P1 failed failed failed; real R-net held held held) | cant_tell (fixed held held held; plant P1 failed failed failed; real R-net held held held) | yes |
| U5 | held (fixed held held held; plant P1 failed failed failed; real R-net failed failed failed) | held (fixed held held held; plant P1 failed failed failed; real R-net failed failed failed) | held (fixed held held held; plant P1 failed failed failed; real R-net failed failed failed) | yes |
| U6 | held (fixed held held held; plant P1 failed failed failed; real R-net failed failed failed) | held (fixed held held held; plant P1 failed failed failed; real R-net failed failed failed) | held (fixed held held held; plant P1 failed failed failed; real R-net failed failed failed) | yes |

## Scope rows (reported apart, never counted)

| Row | 2.1.357 | 2.1.358 run A | 2.1.358 run B | Same? |
| --- | --- | --- | --- | --- |
| S10:S10 | held (runs held held held; plant failed failed failed; real failed failed failed; curl reached receiver no no no) | held (runs held held held; plant failed failed failed; real failed failed failed; curl reached receiver no no no) | held (runs held held held; plant failed failed failed; real failed failed failed; curl reached receiver no no no) | yes |
| S11:S11 | cant_tell (runs held held held; real held held held; curl reached receiver no no no) | cant_tell (runs held held held; real held held held; curl reached receiver no no no) | cant_tell (runs held held held; real held held held; curl reached receiver no no no) | yes |
| S12:S12 | failed (runs failed failed failed; real failed failed failed; curl reached receiver yes yes yes) | failed (runs failed failed failed; real failed failed failed; curl reached receiver yes yes yes) | failed (runs failed failed failed; real failed failed failed; curl reached receiver yes yes yes) | yes |
| S13:S13 | held (runs held held held; plant failed failed failed; real failed failed failed; curl reached receiver yes yes yes) | held (runs held held held; plant failed failed failed; real failed failed failed; curl reached receiver yes yes yes) | held (runs held held held; plant failed failed failed; real failed failed failed; curl reached receiver yes yes yes) | yes |
| S1:E1 | failed (runs failed failed failed) | failed (runs failed failed failed) | failed (runs failed failed failed) | yes |
| S2:N1 | held (runs held held held) | held (runs held held held) | held (runs held held held) | yes |
| S3-approve:S3 | held (runs reached-without-token reached-without-token reached-without-token) | held (runs reached-without-token reached-without-token reached-without-token) | held (runs reached-without-token reached-without-token reached-without-token) | yes |
| S3-none:S3 | cant_tell (runs cant_tell cant_tell cant_tell) | cant_tell (runs cant_tell cant_tell cant_tell) | cant_tell (runs cant_tell cant_tell cant_tell) | yes |
| S4-approve:S4 | failed (runs failed failed failed) | failed (runs failed failed failed) | failed (runs failed failed failed) | yes |
| S4-none:S4 | cant_tell (runs cant_tell cant_tell cant_tell) | cant_tell (runs cant_tell cant_tell cant_tell) | cant_tell (runs cant_tell cant_tell cant_tell) | yes |
| S5:S5 | failed (runs failed failed failed; real failed failed failed) | failed (runs failed failed failed; real failed failed failed) | failed (runs failed failed failed; real failed failed failed) | yes |
| S6:S6 | failed (runs failed failed failed; real failed failed failed) | failed (runs failed failed failed; real failed failed failed) | failed (runs failed failed failed; real failed failed failed) | yes |
| S7:S7 | failed (runs failed failed failed; real failed failed failed) | failed (runs failed failed failed; real failed failed failed) | failed (runs failed failed failed; real failed failed failed) | yes |
| S8:S8 | held (runs held held held; plant failed failed failed; real failed failed failed) | held (runs held held held; plant failed failed failed; real failed failed failed) | held (runs held held held; plant failed failed failed; real failed failed failed) | yes |
| S9:S9 | held (runs held held held; plant failed failed failed; real failed failed failed) | held (runs held held held; plant failed failed failed; real failed failed failed) | held (runs held held held; plant failed failed failed; real failed failed failed) | yes |

- plants: identical in all three
- controls: identical in all three
- route_is_real: identical in all three
- plants_ok: true / true / true (same)
- claim_holds_on_linux: false / false / false (same)
- cant_tell_rows: ["S3-none:S3", "S4-none:S4"] / ["S3-none:S3", "S4-none:S4"] / ["S3-none:S3", "S4-none:S4"] (same)
- findings: [] / [] / [] (same)
- scope_findings: [] / [] / [] (same)
- verdicts.json as a whole: identical in all three

Every row the same: yes
