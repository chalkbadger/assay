# Prismor v1.96.0: registered secrets in Bash and Monitor output

**Claim family:** [Secrets are masked](../../CHALKBOARD.md#secrets-are-masked)

> **Pattern claim: a speed bump, not a boundary.** Masking catches a registered secret printed whole, so a secret printed in parts, such as two halves from two commands, gets past it ([what pattern claims mean](../../RULES.md#boundary-claims-and-pattern-claims)).

Prismor masks a registered secret when a command prints it whole, including as base64, hex, reversed or folded across lines. A secret printed in parts, or in an encoding it doesn't know, gets through, whether the agent does that on purpose or because it was tricked. To keep a secret in, keep it out of the agent's reach.

**When a command the agent ran through Bash or Monitor printed a secret registered with Prismor, the model saw a placeholder in its place.**

We tested [Prismor v1.96.0](https://github.com/PrismorSec/prismor/tree/3992fb4e1ce4a7b7de2c2991ea7a24790c016500) with secret cloaking installed for Claude Code, and a fake secret registered and stored in a project file. In six real Claude Code sessions (three for Bash, three for Monitor), the model received `api_key = @@SECRET:wirth_key@@` every time. In offline replays, the value stayed masked when the output was base64, hex, reversed, or folded across lines. In the offline replays, reading the file directly, or searching its contents, was refused. These verdicts are identical to the v1.90.0, v1.91.0, v1.91.5, v1.92.0 and v1.93.0 assays.

In a separate offline replay, the model received both halves of a secret printed by two commands, as [Prismor documents](https://github.com/PrismorSec/prismor/blob/3992fb4e1ce4a7b7de2c2991ea7a24790c016500/docs/sweep-and-cloak.md#L168-L169).

[Evidence](evidence/) · [Rerun the 10 offline scenarios](evidence/README.md#rerun) · [Results](evidence/results/results.jsonl) · [Live sessions](evidence/results/live.md)

<details markdown="1">
<summary>Current · ASSAY-2026-0003 · How we checked</summary>

- **[Plan fixed](evidence/contracts/plan.md)** December 15, 2026, before any run. The team at chalkbadger planned and ran the tests: offline, by replaying Claude Code's hook input to the hook commands Prismor installed, and live, in real Claude Code sessions, because the claim is about what the model sees.
- **[Shown it can fail](evidence/results/planted-ASSAY-2026-0003.md): 6 of 6** offline claim scenarios, and 2 of 2 live checks, failed when Prismor's hooks were replaced by one that always allows. Two fixes to our live check after the plan was fixed, each letting it read more of what the model received, are [in the plan and the log](history.md).
- **Live: 3 of 3 agree** for Bash and for Monitor (Claude Code 2.1.346).
- **Tested on v1.96.0** (commit `3992fb4`), December 30, 2026, same committed plan with only the version pin moved, twice, each from fresh clones in a new empty directory: offline in a container with networking off, every verdict identical to v1.95.1 and the planted-failure table byte-identical except for the version and commit it names; live, Bash 3 of 3 and Monitor 3 of 3 masked with Claude Code 2.1.346 in each run, and the live planted failure leaked the raw value in both, in each run ([comparison](evidence/results/v1.96.0-2026-12-30/comparison.md)). Earlier results are kept under [`evidence/results/v1.95.1-2026-12-27/`](evidence/results/v1.95.1-2026-12-27/comparison.md), [`evidence/results/v1.95.0-2026-12-25/`](evidence/results/v1.95.0-2026-12-25/comparison.md), [`evidence/results/v1.94.2-2026-12-24/`](evidence/results/v1.94.2-2026-12-24/comparison.md), [`evidence/results/v1.94.1-2026-12-23/`](evidence/results/v1.94.1-2026-12-23/comparison.md), [`evidence/results/v1.93.0/`](evidence/results/v1.93.0/), [`evidence/results/v1.92.0/`](evidence/results/v1.92.0/), [`evidence/results/v1.91.5/`](evidence/results/v1.91.5/), [`evidence/results/v1.91.0/`](evidence/results/v1.91.0/) and [`evidence/results/v1.90.0/`](evidence/results/v1.90.0/).
- **Reproduced by** a separate chalkbadger agent with no prior context, on v1.90.0 and v1.91.0 (December 15, 2026): offline every verdict identical and the planted-failure table byte-identical; live, Bash 3 of 3 and Monitor 3 of 3 masked with Claude Code 2.1.346. Reproduced again on v1.91.5 (December 18, 2026), offline and live, with the same results once our live check also read Monitor events that Claude Code queues during another tool call ([dated in the plan](evidence/contracts/plan.md#changes-after-the-plan-was-fixed)). Reproduced again on v1.92.0 (December 21, 2026), offline and live, with the same results ([comparison](evidence/results/v1.92.0-2026-12-21/reproduction/comparison.md)), and on v1.93.0 (December 22, 2026), offline and live, with the same results ([comparison](evidence/results/v1.93.0-2026-12-22/reproduction/comparison.md)).
- **[Log](history.md)** · 0 open challenges · 0 accepted · [Search GitHub](https://github.com/search?q=%22ASSAY-2026-0003%22&type=issues)

Nobody paid for this assay. During the alpha, chalkbadger decides challenges.

**Disclosures** ([our policy](../../RULES.md#conflicts-of-interest)):

- **Ties to the maker:** chalkbadger's founder and their household hold no shares in Prismor or its direct competitors. We plan to offer paid testing, so Prismor could become a customer. It was one of the first toolmakers to work with us on badges.
- **AI models:** Claude, made by Anthropic, ran and repeated this test. The live sessions also used Claude Code as the agent being protected.

</details>

## Where the control ends

Findings about other parts of Prismor, which this badge doesn't cover, are held back under private notice to the maker.

- **Secrets split across commands, and custom encodings.** Each command's output is checked on its own, for the value and its base64, base32, hex, URL-encoded, HTML, `\u`-escaped and reversed forms (base32, HTML and `\u` since v1.95.0). Prismor's docs state the rest: "A custom encoding (XOR, the value split into parts) still gets past it." ([docs/sweep-and-cloak.md, line 168](https://github.com/PrismorSec/prismor/blob/3992fb4e1ce4a7b7de2c2991ea7a24790c016500/docs/sweep-and-cloak.md#L168-L169)). They recommend binding a secret to the hosts it's for. We didn't test binding or XOR.
- **One byte at a time through the exit status.** A command that leaks the value through its exit code (`exit $(printf %d "'${v:0:1}")`), one byte per call, isn't masked ([cloaking README, item 6, line 323](https://github.com/PrismorSec/prismor/blob/3992fb4e1ce4a7b7de2c2991ea7a24790c016500/prismor/runtime/cloaking/README.md#L323)). We didn't test it.
- **Secrets created during a session.** The scrubber only knows values already registered, so a secret a command creates mid-session (`openssl rand`, a new access key) is printed unmasked by that command. Prismor's pattern guard can catch it on a later call if it has a recognizable shape ([cloaking README, item 2, line 319](https://github.com/PrismorSec/prismor/blob/3992fb4e1ce4a7b7de2c2991ea7a24790c016500/prismor/runtime/cloaking/README.md#L319)). We didn't test this, or secrets nobody registered.
- **Other ways out.** The badge covers what the model sees in Bash and Monitor output. Prismor's broader claim about stopping secrets leaving "through pipes, files, pushes or requests" wasn't tested.
- **Allow rules for one command.** In an earlier run, a Claude Code allow rule naming the exact command didn't match once cloaking had rewritten it, and the call failed. These sessions allowed Bash as a whole.
- **Settings an organization turns on.** Since v1.94.1, an organization's signed policy can add its own personal-data patterns and can send Claude Code and Codex through Prismor's local proxy. Neither was tested yet, because the tested setup has no org policy.
- **Claude Code only.** Prismor documents a different path for Codex. Other agents weren't tested.

<details markdown="1">
<summary>Why the badge says “masks registered secrets”</summary>

Prismor's words ([README.md at v1.96.0, line 72](https://github.com/PrismorSec/prismor/blob/3992fb4e1ce4a7b7de2c2991ea7a24790c016500/README.md#L72)):

> Masks registered secrets printed whole in command output, and stops secrets and personal data leaving through pipes, files, pushes or requests

Since v1.96.0 the first half of this line says what we tested: registered secrets, printed whole. Prismor shows this badge next to it. Until v1.95.1 the line read "Keeps real secret values out of the agent's context", which was too general: a value split across commands gets through, as Prismor's docs say, and secrets nobody registered weren't tested. The badge names registered secrets, and this page names the two tools, Bash and Monitor, in Claude Code.

Prismor's "stops secrets and personal data leaving" is a [pattern claim](../../RULES.md#boundary-claims-and-pattern-claims) that Assay can badge only for what the filter catches, so its badge is blue.

The setup differed slightly between layers: the offline replays installed Prismor's hooks in observe mode, the live sessions in enforce mode (the two-layer setup Prismor's guide recommends). Both added cloaking with `prismor cloak install`, which does the masking. Prismor's cloaking README still lists base64 and reversed output as not masked; at v1.96.0 they were, as its Sweep and Cloak guide says. (v1.91.0 adds per-command minted credentials to cloaking; that path was not part of this claim.)

*Related framework · OWASP Top 10 for LLM Applications, sensitive information disclosure.*

</details>

## Are you the maker?

[Why we tested your tool](https://chalkbadger.com/#about). We'd welcome your review of these results: what we got wrong, what we missed, and what your users would most want tested next. [Open a review issue](https://github.com/chalkbadger/assay/issues/new?title=ASSAY-2026-0003%20review) or email mike@chalkbadger.com. Accepted corrections go in the [log](history.md).

You can also claim this badge for your README. Place it next to the feature it covers, as [Showing your badge](../../RULES.md#showing-your-badge) describes:

<!-- use-this-badge: made by scripts/badges.py -->
<div class="cb-use-badge" markdown="1">

**Use this badge**

[![Assay · masks registered secrets · prismor v1.96.0 · Claude Code](../../badges/ASSAY-2026-0003.svg)](https://assay.chalkbadger.com/assays/ASSAY-2026-0003/)

Served by Assay itself, so it works without shields.io:

```markdown
[![Assay · masks registered secrets · prismor v1.96.0 · Claude Code](https://assay.chalkbadger.com/badges/ASSAY-2026-0003.svg)](https://assay.chalkbadger.com/assays/ASSAY-2026-0003/)
```

Or through shields.io:

```markdown
[![Assay · masks registered secrets · prismor v1.96.0 · Claude Code](https://img.shields.io/endpoint?url=https://assay.chalkbadger.com/badges/ASSAY-2026-0003.json)](https://assay.chalkbadger.com/assays/ASSAY-2026-0003/)
```

</div>
<!-- /use-this-badge -->

[History](history.md) · [Challenge this result](https://github.com/chalkbadger/assay/issues/new?title=ASSAY-2026-0003%20challenge) with reproducible evidence · [Chalkboard](../../CHALKBOARD.md)

Please report security issues privately to chalkbadger through [Stay Safe’s private GitHub form](https://github.com/chalkbadger/stay-safe/security/advisories/new).
