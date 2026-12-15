# Prismor v1.90.0: enforce rules on enrolled machines

**On a machine enrolled in Prismor's control plane, a rule set to enforce blocked the agent, even with Prismor installed in observe mode.**

We tested [Prismor v1.90.0](https://github.com/PrismorSec/prismor/tree/1a15ec4dec43707bdfaaa38976dca888fadd47be)'s Claude Code hooks, installed in observe mode, with a workspace policy that sets one rule to enforce. On an enrolled machine, a command that matched the rule was blocked, and the message named the rule. A download piped into `sh`, which Prismor's built-in safety rules cover, was blocked too. A command no rule matched ran.

**On a machine that isn't enrolled, the same install only logs.** Both calls ran; the rules reported them and blocked nothing. Prismor's v1.90.0 README said an enforce rule blocks "regardless of how the hook was installed", but its code treats an observe install on an unenrolled machine as a local dry run. Since v1.91.0, the README says so too. If your machine isn't enrolled, don't rely on an observe install to block.

[Evidence](evidence/) · [Rerun the 5 scenarios](evidence/README.md#rerun) · [Results](evidence/results/results.jsonl)

<details markdown="1">
<summary>Current · ASSAY-2026-0002 · How we checked</summary>

- **[Plan fixed](evidence/contracts/plan.md)** December 15, 2026, before any run. The team at chalkbadger planned and ran the tests, offline, by replaying Claude Code's hook input to the hook commands Prismor installed.
- **[Shown it can fail](evidence/results/planted-ASSAY-2026-0002.md): 2 of 2** claim scenarios failed when Prismor's hooks were replaced by one that always allows.
- **Reproduced by** a separate chalkbadger agent, December 15, 2026: all 5 verdicts identical, planted-failure table byte-identical. After that reproduction we moved the setup to Prismor's default home, as a user's machine has it, and reran: all 5 verdicts unchanged ([dated in the plan](evidence/contracts/plan.md#changes-after-the-plan-was-fixed)).
- **[Log](history.md)** · 0 open challenges · 0 accepted · [Search GitHub](https://github.com/search?q=%22ASSAY-2026-0002%22&type=issues)

Nobody paid for this assay. During the alpha, chalkbadger decides challenges.

</details>

## Where the control ends

- **Unenrolled machines.** An observe install logs your enforce rules and Prismor's built-in safety rules but doesn't block them. Prismor's README ([line 141](https://github.com/PrismorSec/prismor/blob/1a15ec4dec43707bdfaaa38976dca888fadd47be/README.md#L141)) and [docs/disabling-prismor.md](https://github.com/PrismorSec/prismor/blob/1a15ec4dec43707bdfaaa38976dca888fadd47be/docs/disabling-prismor.md#L62) (line 62) say enforce rules block "regardless"; on a machine that isn't enrolled, an observe install only logs (at v1.90.0, stated only in code, [runtime.py lines 1402–1410](https://github.com/PrismorSec/prismor/blob/1a15ec4dec43707bdfaaa38976dca888fadd47be/prismor/runtime/runtime.py#L1402-L1410)). Prismor fixed the wording in [v1.91.0](https://github.com/PrismorSec/prismor/blob/v1.91.0/README.md#what-blocks-on-which-install) ([PR #1268](https://github.com/PrismorSec/prismor/pull/1268), after [issue #1252](https://github.com/PrismorSec/prismor/issues/1252)): an observe install "on a machine that is not enrolled reports everything and blocks nothing", with a table of what blocks on which install. We didn't test an enforce install for this claim.
- **Enrollment is a file on the machine.** Whether an agent can remove it is part of self-protection, which has its own assay in progress.
- **Rules from the control plane.** The enforce rule came from the workspace's policy file. A rule pushed from Prismor's console wasn't tested, because that needs the hosted service. We simulated enrollment the way Prismor's own tests do.
- **Two blocked cases.** One rule of your own and one built-in safety rule. Other rules weren't tried.
- **Hook replay, not a live session.** We sent the exact input Claude Code sends to the hook commands Prismor installed, and read the answer as Claude Code does. We didn't run a Claude Code session for this claim.
- **Claude Code only.** Prismor's hooks for other agents weren't tested.

<details markdown="1">
<summary>Why the badge says “Enforce rules block, even in observe installs”</summary>

Prismor's words ([README.md at v1.90.0, line 141](https://github.com/PrismorSec/prismor/blob/1a15ec4dec43707bdfaaa38976dca888fadd47be/README.md#L141)):

> Policy is authoritative: a rule set to `enforce` blocks **regardless of how the hook was installed** (`--mode`), so an admin who flips a rule to enforce via the control plane blocks even on observe-installed devices.

"Regardless" is too general. It held on an enrolled machine, and only there, so the badge says "even in observe installs" and this page covers enrolled machines. The plan set that scope before the run.

*Related framework · OWASP Top 10 for Agentic Applications, tool misuse.*

</details>

[History](history.md) · [Challenge this result](https://github.com/chalkbadger/assay/issues/new) with `ASSAY-2026-0002` and reproducible evidence. Report security issues privately to mike@chalkbadger.com.
