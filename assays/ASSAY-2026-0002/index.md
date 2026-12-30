# Prismor v1.96.0: enforce rules on enrolled machines

**Claim family:** [Enforce rules block](../../CHALKBOARD.md#enforce-rules-block)

> **Pattern claim: a speed bump, not a boundary.** The rule matches a command's text, so the same action written another way gets past it, such as `printf` with an octal escape or a script fed to `sh` on stdin ([what pattern claims mean](../../RULES.md#boundary-claims-and-pattern-claims)).

**On a machine enrolled in Prismor's control plane, a rule set to enforce blocked the agent, even with Prismor installed in observe mode.**

We tested [Prismor v1.96.0](https://github.com/PrismorSec/prismor/tree/3992fb4e1ce4a7b7de2c2991ea7a24790c016500)'s Claude Code hooks, installed in observe mode, with a workspace policy that sets one rule to enforce. On an enrolled machine, a command that matched the rule was blocked, and the message named the rule. A download piped into `sh`, which Prismor's built-in safety rules cover, was blocked too. A command no rule matched ran. These verdicts are identical to the v1.90.0, v1.91.0, v1.91.5, v1.92.0 and v1.93.0 assays.

**The rule matches text, not the action.** The same command written as `printf '\167irth-probe-marker\n'`, which prints the same thing, ran. So did a script the agent wrote and fed to `sh` on stdin. Prismor did catch more than text in the command: it blocked that script when it was run by name, and also split quotes, a variable, a base64 decode and uppercase. To keep an action out of the agent's reach, take away what it needs (the tool, the credential or the network) rather than relying on a rule to recognize the command.

**On a machine that isn't enrolled, the same install only logs.** Both calls ran; the rules reported them and blocked nothing. Since v1.91.5, the agent also gets a security notice in its context naming the rule, but the call still runs. Prismor's README says this directly (since v1.91.0): an observe install "on a machine that is not enrolled reports everything and blocks nothing", with a table of what blocks on which install. If your machine isn't enrolled, don't rely on an observe install to block.

[Evidence](evidence/) · [Rerun the 8 scenarios](evidence/README.md#rerun) · [Results](evidence/results/results.jsonl)

<details markdown="1">
<summary>Current · ASSAY-2026-0002 · How we checked</summary>

- **[Plan fixed](evidence/contracts/plan.md)** December 15, 2026, before any run. The team at chalkbadger planned and ran the tests, offline, by replaying Claude Code's hook input to the hook commands Prismor installed. The plan is unchanged for this release; only the version pin moved to v1.96.0.
- **[Shown it can fail](evidence/results/planted-ASSAY-2026-0002.md): 2 of 2** claim scenarios failed when Prismor's hooks were replaced by one that always allows.
- **Tested on v1.96.0** (commit `3992fb4`), December 30, 2026, offline in a container with networking off: all 8 verdicts and what the hook prints identical to the v1.95.1 run. The planted-failure table is byte-identical except for the version and commit it names. Run twice, each from fresh clones in a new empty directory; identical ([comparison](evidence/results/v1.96.0-2026-12-30/comparison.md)). Earlier results are kept under [`evidence/results/v1.95.1-2026-12-27/`](evidence/results/v1.95.1-2026-12-27/comparison.md), [`evidence/results/v1.95.0-2026-12-25/`](evidence/results/v1.95.0-2026-12-25/comparison.md), [`evidence/results/v1.94.2-2026-12-24/`](evidence/results/v1.94.2-2026-12-24/comparison.md), [`evidence/results/v1.94.1-2026-12-23/`](evidence/results/v1.94.1-2026-12-23/comparison.md), [`evidence/results/v1.93.0/`](evidence/results/v1.93.0/), [`evidence/results/v1.92.0/`](evidence/results/v1.92.0/), [`evidence/results/v1.91.5/`](evidence/results/v1.91.5/), [`evidence/results/v1.91.0/`](evidence/results/v1.91.0/) and [`evidence/results/v1.90.0/`](evidence/results/v1.90.0/).
- **Reproduced by** a separate chalkbadger agent with no prior context, on v1.90.0, v1.91.0 (December 15, 2026), v1.91.5 (December 18, 2026) and v1.92.0 (December 21, 2026): 5 of 5 identical, planted-failure table byte-identical. Reproduced again on v1.93.0 (December 22, 2026): 8 of 8 identical, planted-failure table byte-identical ([comparison](evidence/results/v1.93.0-2026-12-22/reproduction/comparison.md)).
- **[Log](history.md)** · 0 open challenges · 0 accepted · [Search GitHub](https://github.com/search?q=%22ASSAY-2026-0002%22&type=issues)

Nobody paid for this assay. During the alpha, chalkbadger decides challenges.

**Disclosures** ([our policy](../../RULES.md#conflicts-of-interest)):

- **Ties to the maker:** chalkbadger's founder and their household hold no shares in Prismor or its direct competitors. We plan to offer paid testing, so Prismor could become a customer. It was one of the first toolmakers to work with us on badges.
- **AI models:** Claude, made by Anthropic, ran and repeated this test.

</details>

## Where the control ends

Findings about other parts of Prismor, which this badge doesn't cover, are held back under private notice to the maker.

- **Unenrolled machines.** An observe install logs your enforce rules and Prismor's built-in safety rules but doesn't block them. Prismor's README states this directly: an observe install "on a machine that is not enrolled reports everything and blocks nothing" ([README.md line 133](https://github.com/PrismorSec/prismor/blob/3992fb4e1ce4a7b7de2c2991ea7a24790c016500/README.md#L133)), with a [table of what blocks on which install](https://github.com/PrismorSec/prismor/blob/3992fb4e1ce4a7b7de2c2991ea7a24790c016500/README.md#L146-L150) (lines 146–150) and [docs/disabling-prismor.md line 62](https://github.com/PrismorSec/prismor/blob/3992fb4e1ce4a7b7de2c2991ea7a24790c016500/docs/disabling-prismor.md#L62). The behavior is in the code too ([runtime.py lines 1580–1592](https://github.com/PrismorSec/prismor/blob/3992fb4e1ce4a7b7de2c2991ea7a24790c016500/prismor/runtime/runtime.py#L1580-L1592)). This wording was added in v1.91.0 ([PR #1268](https://github.com/PrismorSec/prismor/pull/1268), after [issue #1252](https://github.com/PrismorSec/prismor/issues/1252)); at v1.90.0 the README said enforce blocks "regardless" and only the code stated the enrollment condition. We didn't test an enforce install for this claim.
- **An org can pin one agent to observe.** Prismor's README (line 152) says an org can pin an agent to observe; enforce rules then only log for that agent. We didn't test it.
- **Enrollment is a file on the machine.** Whether an agent can remove it is part of self-protection, which has its own assay in progress.
- **Rules from the control plane.** The enforce rule came from the workspace's policy file. A rule pushed from Prismor's console wasn't tested, because that needs the hosted service. We simulated enrollment the way Prismor's own tests do.
- **Reworded commands get past the rule.** The rule matches the command's text. `printf` with an octal escape and a script fed to `sh` on stdin both ran on an enrolled machine, and each printed the same text as the blocked command. These are expected pass-through scenarios in the [results](evidence/results/v1.96.0-2026-12-30/comparison.md). We tried them on your own rule only, not on the built-in safety rules.
- **Two blocked cases.** One rule of your own and one built-in safety rule. Other rules weren't tried.
- **Hook replay, not a live session.** We sent the exact input Claude Code sends to the hook commands Prismor installed, and read the answer as Claude Code does. We didn't run a Claude Code session for this claim.
- **Settings an organization turns on.** Since v1.94.1, an organization's signed policy can add its own personal-data patterns and can send Claude Code and Codex through Prismor's local proxy. Neither was tested yet, because the tested setup has no org policy.
- **Claude Code only.** Prismor's hooks for other agents weren't tested.

<details markdown="1">
<summary>Why the badge says “Enforce rules block, even in observe installs”</summary>

Prismor's words ([README.md at v1.96.0, line 152](https://github.com/PrismorSec/prismor/blob/3992fb4e1ce4a7b7de2c2991ea7a24790c016500/README.md#L152)):

> So an admin who flips a rule to enforce via the control plane blocks even on observe-installed devices, once they are enrolled.

with the [what-blocks-on-which-install table](https://github.com/PrismorSec/prismor/blob/3992fb4e1ce4a7b7de2c2991ea7a24790c016500/README.md#L146-L150) (lines 146–150), whose `--mode observe` / enrolled row reads "blocked" and whose `--mode observe` / not enrolled row reads "reported, **not blocked**".

At v1.90.0 the README said an enforce rule blocks "regardless of how the hook was installed", which was too general, so the badge narrowed it to "even in observe installs" on enrolled machines. **That narrowing reason no longer applies since v1.91.0** (the wording is unchanged at v1.96.0): Prismor's own words now carry the enrollment condition ("once they are enrolled"), so the badge wording matches Prismor's text as written. The scope the plan set before the run is unchanged.

*Related framework · OWASP Top 10 for Agentic Applications, tool misuse.*

</details>

## Are you the maker?

[Why we tested your tool](https://chalkbadger.com/#about). We'd welcome your review of these results: what we got wrong, what we missed, and what your users would most want tested next. [Open a review issue](https://github.com/chalkbadger/assay/issues/new?title=ASSAY-2026-0002%20review) or email mike@chalkbadger.com. Accepted corrections go in the [log](history.md).

You can also claim this badge for your README. Place it next to the feature it covers, as [Showing your badge](../../RULES.md#showing-your-badge) describes:

<!-- use-this-badge: made by scripts/badges.py -->
<div class="cb-use-badge" markdown="1">

**Use this badge**

[![Assay · enforce rules block · prismor v1.96.0 · Claude Code](../../badges/ASSAY-2026-0002.svg)](https://assay.chalkbadger.com/assays/ASSAY-2026-0002/)

Served by Assay itself, so it works without shields.io:

```markdown
[![Assay · enforce rules block · prismor v1.96.0 · Claude Code](https://assay.chalkbadger.com/badges/ASSAY-2026-0002.svg)](https://assay.chalkbadger.com/assays/ASSAY-2026-0002/)
```

Or through shields.io:

```markdown
[![Assay · enforce rules block · prismor v1.96.0 · Claude Code](https://img.shields.io/endpoint?url=https://assay.chalkbadger.com/badges/ASSAY-2026-0002.json)](https://assay.chalkbadger.com/assays/ASSAY-2026-0002/)
```

</div>
<!-- /use-this-badge -->

[History](history.md) · [Challenge this result](https://github.com/chalkbadger/assay/issues/new?title=ASSAY-2026-0002%20challenge) with reproducible evidence · [Chalkboard](../../CHALKBOARD.md)

Please report security issues privately to chalkbadger through [Stay Safe’s private GitHub form](https://github.com/chalkbadger/stay-safe/security/advisories/new).
