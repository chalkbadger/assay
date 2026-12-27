# ASSAY-2026-0016 log

[Langfuse 4.106.0](https://github.com/langfuse/langfuse/releases/tag/v4.106.0) · [a typed word allows only matching tools](index.md)

| Date | Type | From | Entry |
| --- | --- | --- | --- |
| 2026-12-22 | Plan fixed | chalkbadger | Our 4.103.0 check of MCP access policies, with its scripts, published on [chalkbadger/assay#61](https://github.com/chalkbadger/assay/issues/61) before any fix: a recording MCP server, plain and virtual servers, policies made through Langfuse's API and in the web form, 3 runs from an empty database. That method is [the plan](evidence/PLAN.md). |
| 2026-12-22 | Tested | chalkbadger | 4.103.0: with a policy made by typing `search`, Enter saved `elasticsearch:*` and `elasticsearch:drop_cluster` ran; through a virtual server, `elasticsearch__drop_cluster` and `search-service__delete_index` ran. Plain servers held when the form saved `*:*search*`. All 3 runs agreed. |
| 2026-12-22 | Report | @weiks (chalkbadger) | [langfuse/langfuse#22830](https://github.com/langfuse/langfuse/issues/22830): typing a word can still allow whole servers, by Enter and through virtual servers. |
| 2026-12-22 | Toolmaker response | Langfuse | @wochinge merged [#22831](https://github.com/langfuse/langfuse/pull/22831) (Enter picks "Tool name contains" over a server whose name contains the word) and closed #22830: "just released a fix for this!" |
| 2026-12-23 | Toolmaker response | Langfuse | [#22832](https://github.com/langfuse/langfuse/pull/22832) by @wochinge: a policy entry checks the server and the tool name separately, and virtual servers match a tool by its own name. Both fixes first released in [v4.104.0](https://github.com/langfuse/langfuse/releases/tag/v4.104.0). |
| 2026-12-25 | Tested | chalkbadger | 4.104.0 and 4.105.0, same scripts with the changes the plan lists: all 7 routes held in all 3 runs. Enter saved `bundle:search`, fewer tools than the word, in all 6 runs. 4.103.0 rerun the same day: same failures as on December 22. [Results](evidence/README.md#what-the-results-show) |
| 2026-12-25 | Reproduction | Separate chalkbadger agent | Every case on 4.104.0, 4.105.0 and 4.103.0, 3 runs each, on a fresh computer, from the steps on #61 only: 4.105.0 and 4.103.0 matched ours line for line. On 4.104.0, run 1's Enter saved `*:*search*` instead of `bundle:search`; nothing outside the word got through in any run. No gaps in the written steps needed a fix. [Reproduction](evidence/reproduction-2026-12-25/comparison.md) |
| 2026-12-25 | Issued | chalkbadger | [Current](index.md) for 4.105.0 self-hosted, policies assigned to gateway keys: “a typed word allows only matching tools · langfuse 4.105.0”. Out of scope: group and user assignments, excludes, other words, Langfuse Cloud. |
| 2026-12-27 | Tested | chalkbadger | [v4.106.0](https://github.com/langfuse/langfuse/releases/tag/v4.106.0) (commit `56b5f7a`, released 2026-12-27), with the same scripts, unchanged. Two runs, [run A](evidence/results/v4.106.0-2026-12-27/summary.md) and [run B](evidence/results/v4.106.0-2026-12-27-b/summary.md), each from a fresh clone and fresh image downloads and each 3 times from an empty database: all 7 routes held, and every case, tool list and saved policy matched 4.105.0. 4.103.0, run alongside as the planted failure, failed as it did on December 25 ([run A](evidence/results/v4.103.0-2026-12-27/summary.md), [run B](evidence/results/v4.103.0-2026-12-27-b/summary.md)). |
| 2026-12-27 | Issued | chalkbadger | [Current](index.md), on 4.106.0 |

[Search for this ID](https://github.com/search?q=%22ASSAY-2026-0016%22&type=issues) · [Challenge the result](https://github.com/chalkbadger/assay/issues/new?title=ASSAY-2026-0016%20challenge)

Report security issues privately to chalkbadger through [Stay Safe’s private GitHub form](https://github.com/chalkbadger/stay-safe/security/advisories/new).
