# First macOS live runs on v0.1.5: stopped by a usage limit

The token's account hit its 5-hour usage limit on December 28, 2026, at about 12:23 UTC, during `m1-plant`. All 324 sessions from then on ended with `usage_limit_reached` (HTTP 429) before the model answered, so no tool call reached Deadstop. They say nothing about Deadstop, and every row they belong to is can't tell.

`m1` itself finished before the limit and held. It's here because its plant and controls didn't run, and item 7 of the plan's December 25 entry reruns the whole test, with its controls and plants, once. The reruns are in `../v0.1.5/`. `m2`, its plant and its controls finished before the limit, so they weren't rerun.
