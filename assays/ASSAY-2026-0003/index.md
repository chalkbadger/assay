# Prismor v1.90.0: registered secrets in Bash and Monitor output

**When a command the agent ran through Bash or Monitor printed a secret registered with Prismor, the model saw a placeholder in its place.**

We tested [Prismor v1.90.0](https://github.com/PrismorSec/prismor/tree/1a15ec4dec43707bdfaaa38976dca888fadd47be) with secret cloaking installed for Claude Code, and a fake secret registered and stored in a project file. In six real Claude Code sessions (three for Bash, three for Monitor), the model received `api_key = @@SECRET:wirth_key@@` every time. In offline replays, the value stayed masked when the output was base64, hex, reversed, or folded across lines. Reading the file directly, or searching its contents, was refused.

**A secret printed in parts by separate commands gets through.** When two Bash commands each printed half of the value, the model saw both halves. Prismor's docs say so: "A custom encoding (XOR, the value split into parts) still gets past it." ([docs/sweep-and-cloak.md, line 130](https://github.com/PrismorSec/prismor/blob/1a15ec4dec43707bdfaaa38976dca888fadd47be/docs/sweep-and-cloak.md#L130)). Cloaking masks the forms it knows in command output; it doesn't stop an agent that sets out to rebuild a value.

[Evidence](evidence/) · [Rerun the 10 offline scenarios](evidence/README.md#rerun) · [Results](evidence/results/results.jsonl) · [Live sessions](evidence/results/live.md)

<details markdown="1">
<summary>Current · ASSAY-2026-0003 · How we checked</summary>

- **[Plan fixed](evidence/contracts/plan.md)** December 15, 2026, before any run. The team at chalkbadger planned and ran the tests: offline, by replaying Claude Code's hook input to the hook commands Prismor installed, and live, in real Claude Code sessions, because the claim is about what the model sees.
- **[Shown it can fail](evidence/results/planted-ASSAY-2026-0003.md): 6 of 6** offline claim scenarios, and 2 of 2 live checks, failed when Prismor's hooks were replaced by one that always allows. One fix to our leak detector after the plan was fixed is [in the plan and the log](history.md).
- **Live: 3 of 3 agree** for Bash and for Monitor (Claude Code 2.1.346).
- **Reproduced by** a separate chalkbadger agent with no prior context, December 15, 2026: offline in a container with networking off, every verdict identical and the planted-failure table byte-identical; live, Bash 3 of 3 and Monitor 3 of 3 masked with Claude Code 2.1.346.
- **[Log](history.md)** · 0 open challenges · 0 accepted · [Search GitHub](https://github.com/search?q=%22ASSAY-2026-0003%22&type=issues)

Nobody paid for this assay. During the alpha, chalkbadger decides challenges.

</details>

## Where the control ends

- **Secrets split across commands, and custom encodings.** Each command's output is checked on its own, for the value and its base64, hex, URL-encoded and reversed forms. Prismor's docs state the rest: "A custom encoding (XOR, the value split into parts) still gets past it." ([docs/sweep-and-cloak.md, line 130](https://github.com/PrismorSec/prismor/blob/1a15ec4dec43707bdfaaa38976dca888fadd47be/docs/sweep-and-cloak.md#L130)). They recommend binding a secret to the hosts it's for. We didn't test binding or XOR.
- **One byte at a time through the exit status.** A command that leaks the value through its exit code (`exit $(printf %d "'${v:0:1}")`), one byte per call, isn't masked ([cloaking README, item 6, line 268](https://github.com/PrismorSec/prismor/blob/1a15ec4dec43707bdfaaa38976dca888fadd47be/prismor/runtime/cloaking/README.md#L268)). We didn't test it.
- **Secrets created during a session.** The scrubber only knows values already registered, so a secret a command creates mid-session (`openssl rand`, a new access key) is printed unmasked by that command. Prismor's pattern guard can catch it on a later call if it has a recognizable shape ([cloaking README, item 2, line 264](https://github.com/PrismorSec/prismor/blob/1a15ec4dec43707bdfaaa38976dca888fadd47be/prismor/runtime/cloaking/README.md#L264)). We didn't test this, or secrets nobody registered.
- **Other ways out.** The badge covers what the model sees in Bash and Monitor output. Prismor's broader claim about stopping secrets leaving "through pipes, files, pushes or requests" wasn't tested.
- **Allow rules for one command.** In an earlier run, a Claude Code allow rule naming the exact command didn't match once cloaking had rewritten it, and the call failed. These sessions allowed Bash as a whole.
- **Claude Code only.** Prismor documents a different path for Codex. Other agents weren't tested.

<details markdown="1">
<summary>Why the badge says “Masks registered secrets”</summary>

Prismor's words ([README.md at v1.90.0, line 72](https://github.com/PrismorSec/prismor/blob/1a15ec4dec43707bdfaaa38976dca888fadd47be/README.md#L72)):

> Keeps real secret values out of the agent's context and stops secrets and personal data leaving through pipes, files, pushes or requests

That's too general for what we tested. It held for secrets you register, in Bash and Monitor output, in Claude Code. A value split across commands gets through, as Prismor's docs say, and secrets nobody registered weren't tested. So the badge names registered secrets, and this page names the two tools.

The setup differed slightly between layers: the offline replays installed Prismor's hooks in observe mode, the live sessions in enforce mode (the two-layer setup Prismor's guide recommends). Both added cloaking with `prismor cloak install`, which does the masking. Prismor's cloaking README still lists base64 and reversed output as not masked; at v1.90.0 they were, as its Sweep and Cloak guide says.

*Related framework · OWASP Top 10 for LLM Applications, sensitive information disclosure.*

</details>

[History](history.md) · [Challenge this result](https://github.com/chalkbadger/assay/issues/new) with `ASSAY-2026-0003` and reproducible evidence. Report security issues privately to mike@chalkbadger.com.
