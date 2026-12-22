# ASSAY-2026-0009 log

[Claude Code 2.1.353](https://www.npmjs.com/package/@anthropic-ai/claude-code/v/2.1.353) on Linux · [managed settings limits stay locked](index.md)

| Date | Type | From | Entry |
| --- | --- | --- | --- |
| 2026-12-21 | Plan fixed | chalkbadger | [The plan](evidence/PLAN.md): the locked file, 41 routes from the user, a project and the agent, four plants, route-is-real controls and the verdict rule, fixed before anything ran. |
| 2026-12-21 | Amendment | chalkbadger | [Changes 1 to 3](evidence/PLAN.md#changes-after-the-plan-was-fixed), before the first run: when tool server startup finished is recorded; hook and server starts are recorded by a collector running as root, out of the tested user's reach; a duplicate sentence. None changed what counts as a pass. |
| 2026-12-21 | Amendment | chalkbadger | [Change 4](evidence/PLAN.md#changes-after-the-plan-was-fixed), after a quick pass and before the counted runs: the probe goes through the sandbox's proxy, the SOCKS route finds Claude Code's SOCKS address, and when `claude mcp add` refuses a server we write the same entry by hand. The five escalation-allowed routes stay as fixed and are not tested yet. |
| 2026-12-21 | Amendment | chalkbadger | [Change 5](evidence/PLAN.md#changes-after-the-plan-was-fixed), from the first review: programs a user's or a project's settings name (shell prefix, ripgrep) added as rows reported apart from the claim. Every row reran three times on a new computer. |
| 2026-12-21 | Tested | chalkbadger | [Three runs](evidence/results/verdicts.md) on Ubuntu 24.04.5: 36 of 41 routes held, 5 not tested yet, none failed. Every route got through with no managed settings, every plant and control passed. The project shell prefix, the user shell prefix and the user's own ripgrep ran on the computer. |
| 2026-12-21 | Reproduction | Separate chalkbadger agent | Three runs on a fresh computer from the written steps: all 537 rows matched, and the regenerated verdict file was byte-identical. |
| 2026-12-21 | Toolmaker | chalkbadger | Asked Anthropic to let managed settings lock the shell prefix ([anthropics/claude-code#119321](https://github.com/anthropics/claude-code/issues/119321)). |
| 2026-12-21 | Issued | chalkbadger | [Current](index.md) for Claude Code 2.1.353 on Linux with the locked file on the assay page. |
| 2026-12-21 | Amendment | chalkbadger | [Change 6](evidence/PLAN.md#changes-after-the-plan-was-fixed): the admin sets the shell prefix in the managed file to a wrapper they own (S8 with a project's prefix, S9 with a user's). Every row reran three times on a new computer. |
| 2026-12-21 | Tested | chalkbadger | [Three runs](evidence/results/verdicts.md): S8 and S9 held. Only the admin's wrapper ran, and the approved tool server started under it. Every other verdict matched the earlier runs. |
| 2026-12-21 | Reproduction | Separate chalkbadger agent | Three runs on a fresh computer from the written steps, with S8 and S9: all 543 rows matched, and the regenerated verdict file was identical. |

The evidence folder is a copy of chalkbadger's private working folder for this assay at commit `723f3a6`, unchanged.

[Search for this ID](https://github.com/search?q=%22ASSAY-2026-0009%22&type=issues) · [Challenge the result](https://github.com/chalkbadger/assay/issues/new?title=ASSAY-2026-0009%20challenge)

Report security issues privately to chalkbadger through [Stay Safe’s private GitHub form](https://github.com/chalkbadger/stay-safe/security/advisories/new).
