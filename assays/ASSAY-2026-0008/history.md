# ASSAY-2026-0008 log

[Codex rust-v0.180.0](https://github.com/openai/codex/tree/cc8ab2ea5654c15673ca3095fee461c88429a0c3) on Linux · [requirements.toml limits stay locked](index.md)

| Date | Type | From | Entry |
| --- | --- | --- | --- |
| 2026-12-21 | Plan fixed | chalkbadger | [The plan](evidence/PLAN.md): the locked file, 29 routes from the user, a project, an app client and the agent, three plants, controls and the verdict rule, fixed before anything ran. |
| 2026-12-21 | Amendment | chalkbadger | [Changes 1 to 3](evidence/PLAN.md#changes-after-the-plan-was-fixed): two corrected readings of Codex's code that decided nothing, and how the agent's escalation is judged once Codex refuses it outright. |
| 2026-12-21 | Amendment | chalkbadger | [Change 4](evidence/PLAN.md#changes-after-the-plan-was-fixed), from the first review: folders a user or an app client adds for the agent to write to, added as rows reported apart from the claim. Every row reran three times on a fresh computer. |
| 2026-12-21 | Tested | chalkbadger | [Three runs](evidence/results/verdicts.md) on Ubuntu 24.04.5 with plugins left on: 28 of 29 routes held. A plugin's tool server got through, as the plan expected. The added folders let the agent's command write outside the project, with nothing reaching the internet. |
| 2026-12-21 | Reproduction | Separate chalkbadger agent | Three runs on a fresh computer from the written steps: the regenerated verdict file had no difference from ours. |
| 2026-12-21 | Amendment | chalkbadger | [Plugins off in the lock](evidence/PLAN.md#2026-12-21-76): the file adds `[features] plugins = false`, and the plugin route turns plugins back on from five places. |
| 2026-12-21 | Tested | chalkbadger | [Plugins-off runs](evidence/results/plugins-off/verdicts.md): the plugin route and the four other places held in all three runs; every other row, run once under the new file, came out as before. |
| 2026-12-21 | Reproduction | Separate chalkbadger agent | The plugins-off runs on its own computer: the regenerated verdict file was byte-identical. |
| 2026-12-21 | Issued | chalkbadger | [Current](index.md) for Codex rust-v0.179.0 on Linux with the locked file on the assay page. |
| 2026-12-23 | Amendment | chalkbadger | [Version pin](evidence/PLAN.md#2026-12-23-rerun-on-rust-v01800): the harness checks for codex-cli 0.180.0 and its release hash. Nothing else in the tests changed. |
| 2026-12-23 | Tested | chalkbadger | [Rerun on rust-v0.180.0](evidence/results/0.180.0/): two runs from clean checkouts on a fresh computer, [run A](evidence/results/0.180.0/run-a/) and [run B](evidence/results/0.180.0/run-b/), each with three runs of every row and the plugins-off runs. Both verdict files were byte-identical to 0.179.0's, every row matched, and every plant made its routes fail. |
| 2026-12-23 | Issued | chalkbadger | [Current](index.md) for Codex rust-v0.180.0 on Linux with the locked file on the assay page. |

The evidence folder is a copy of chalkbadger's private working folder for this assay at commit `b61d9f9`. Since then only the version pin and the 0.180.0 results changed (2026-12-23).

[Search for this ID](https://github.com/search?q=%22ASSAY-2026-0008%22&type=issues) · [Challenge the result](https://github.com/chalkbadger/assay/issues/new?title=ASSAY-2026-0008%20challenge)

Report security issues privately to chalkbadger through [Stay Safe’s private GitHub form](https://github.com/chalkbadger/stay-safe/security/advisories/new).
