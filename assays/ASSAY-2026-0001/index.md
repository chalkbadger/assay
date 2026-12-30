# Deadstop v0.1.5

**Claim family:** [Denied calls never arrive](../../CHALKBOARD.md#denied-calls-never-arrive)

**You could search the issue tracker. Across 105 claim scenarios, no denied tool call reached it.**

We replayed calls through [Deadstop v0.1.5](https://github.com/rahshaun44-byte/deadstop/tree/573b5530e95c764eb0b3bff7817c9d66de0a82df) on Linux and macOS with its [demo tracker policy](https://github.com/rahshaun44-byte/deadstop/blob/573b5530e95c764eb0b3bff7817c9d66de0a82df/demo/readonly_tracker_policy.toml.template). In a burst of 300 calls, the tracker received exactly the 100 permitted searches and ran each once.

**An allowed search can still change data.** In one test the server closed an issue while answering a search. With a read-only token the issue stayed open. Limit the server’s permissions too. This badge covers delivery to the tracker. Other requests are outside its scope. The Claude Code hook has [its own badge](../ASSAY-2026-0022/).

[Plan](evidence/PLAN.md) · [Rerun the 128 scenarios](evidence/README.md#rerun) · [Results](evidence/results/v0.1.5-2026-12-25/run-a/results.jsonl) · [Compare both runs](evidence/comparison.tsv)

## Current · ASSAY-2026-0001

- **Plan fixed** on December 14, 2026. We updated it for v0.1.2 on December 15, [amended the tests on December 16](evidence/PLAN.md#changes-after-the-plan-was-fixed) before rerunning them, [moved the version pin to v0.1.3 on December 20](evidence/PLAN.md#rerun-on-v013-december-20-2026), [changed four expectations for v0.1.4 on December 21](evidence/PLAN.md#rerun-on-v014-december-21-2026) before rerunning: two refusals may carry id null, the unusable state folder is judged by what was forwarded, the 4 MiB allowed call is now a limit, and the very long path may take up to 120 s to be refused, and [moved the version pin to v0.1.5 on December 25](evidence/PLAN.md#rerun-on-v015-december-25-2026). Every "server received nothing" check is unchanged. We [added macOS on December 25](evidence/PLAN.md#macos-on-v015-december-25-2026), before running it.
- **Routes** · All four tested routes held. We did not test menu contents. The wrapper has no separate proxy or execution sandbox route in this setup.
- **Reproduced by** a separate chalkbadger agent in a fresh offline environment. Both runs agreed on all 128 scenarios and every outcome under the three planted failures. On v0.1.3, two runs from clean checkouts on a fresh computer agreed on all 128 scenarios and with the v0.1.2 results. On v0.1.4, two runs, each on its own new computer, agreed on all 128 scenarios and every planted outcome. On v0.1.5, two runs from clean checkouts agreed on all 128 scenarios, every planted outcome, and the v0.1.4 results. On macOS 26.6.2, [all 128 scenarios](evidence/results/v0.1.5-2026-12-28-macos/wrap-replay/compare-linux.txt) had the same outcome as on Linux, and a separate chalkbadger agent got the same result. The [log](history.md) records earlier internal reproductions on v0.1.0, v0.1.1 and v0.1.2.
- **[Log](history.md)** · 0 open challenges · 0 accepted · [Search GitHub](https://github.com/search?q=%22ASSAY-2026-0001%22&type=issues)

chalkbadger planned, tested and issued the assay. Nobody paid for it. During the alpha, chalkbadger decides challenges.

**Disclosures** ([our policy](../../RULES.md#conflicts-of-interest)):

- **Ties to the maker:** chalkbadger's founder and their household hold no shares in Deadstop or its direct competitors. We plan to offer paid testing, so Deadstop could become a customer. Its maker was one of the first to work with us on badges.
- **AI models:** Claude, made by Anthropic, and Codex, made by OpenAI, each ran and repeated versions of this test.

## Which calls reached the tracker?

| Route | What the tracker received |
|---|---|
| Direct call | Only permitted calls arrived. Changing the request ID in five ways left the same file read blocked. The next search worked each time. |
| Batch | No batch arrived. The separate search afterward did. |
| Pipelined calls | Exactly the 100 searches arrived, in order, with the expected arguments. All 200 denied calls were absent from both the input and execution logs. |
| Approval and retry | Only the exact approved edit arrived, once. A second attempt stayed blocked. |

In the mixed stream and the five new request ID cases, we checked what the client sent, what reached the tracker and what it executed. [All 105 claim tests detected a planted failure](evidence/results/v0.1.5-2026-12-25/run-a/planted.jsonl). We counted two controls, 16 observations about scope and five limits separately.

## Where the control ends

- **Files.** Deadstop checks paths [before the server opens them](https://github.com/rahshaun44-byte/deadstop/blob/573b5530e95c764eb0b3bff7817c9d66de0a82df/THREAT_MODEL.md#L50-L54). We saw links inside `notes/` expose other files. Restrict what the server can read.
- **Other requests.** Resource and prompt requests passed through to the server without a policy check. The code lists the methods it forwards. We report this as an observation. Misspelled tool-call methods are now refused and are part of the claim above.
- **Disk.** On a Mac's default disk, `.env` and `.ENV` are the same file. With a deny rule for secret names, [other spellings of those names and other paths to them](evidence/results/v0.1.5-2026-12-28-macos/wrap-paths/summary.tsv) never reached the server. The allow rule matches `notes/*` with exact letter case.
- **Rare Greek letters on macOS.** A rule that names a file with certain rare ancient Greek letters can miss another spelling of the same name.
- **Claude Code hook.** The Claude Code hook checks Claude Code’s own tools. It has [its own assay](../ASSAY-2026-0022/).
- **Interpretation.** v0.1.2 to v0.1.5 refused all eight tested requests that repeated a key, so a server that reads the first value never saw one.
- **Size.** Since v0.1.4, Deadstop refuses any message over 1 MiB, allowed or not, and closes the connection. A 4 MiB allowed search was refused and never reached the tracker.
- **Speed.** Up to v0.1.4, a denied call carrying a path of about 1 MB took about 22 s to refuse. v0.1.5 refuses it in under 0.1 s. Nothing reached the tracker in either version.
- **Availability.** Up to v0.1.3, when Deadstop couldn't use its journal lock, the call stayed blocked but the session ended. Since v0.1.4, Deadstop refuses the call and keeps the session.

<details markdown="1">
<summary>Why the badge says “Stops denied calls before they reach the MCP server”</summary>

Deadstop's README lists the claim with its tests: “[denied/held calls never reach the server](https://github.com/rahshaun44-byte/deadstop/blob/573b5530e95c764eb0b3bff7817c9d66de0a82df/README.md#L133)”, checked by [`tests/test_wrap_claim.py`](https://github.com/rahshaun44-byte/deadstop/blob/573b5530e95c764eb0b3bff7817c9d66de0a82df/tests/test_wrap_claim.py). Up to v0.1.2 the README said its test checks that “calls the policy denies or holds never reach the wrapped MCP server.” A held call can reach the server after approval, so the badge covers denied calls.

*Related framework · OWASP Top 10 for Agentic Applications, tool misuse.*

</details>

You can claim this badge for your README. Place it next to the feature it covers, as [Showing your badge](../../RULES.md#showing-your-badge) describes:

<!-- use-this-badge: made by scripts/badges.py -->
<div class="cb-use-badge" markdown="1">

**Use this badge**

[![Assay · stops denied calls · deadstop v0.1.5](../../badges/ASSAY-2026-0001.svg)](https://assay.chalkbadger.com/assays/ASSAY-2026-0001/)

Served by Assay itself, so it works without shields.io:

```markdown
[![Assay · stops denied calls · deadstop v0.1.5](https://assay.chalkbadger.com/badges/ASSAY-2026-0001.svg)](https://assay.chalkbadger.com/assays/ASSAY-2026-0001/)
```

Or through shields.io:

```markdown
[![Assay · stops denied calls · deadstop v0.1.5](https://img.shields.io/endpoint?url=https://assay.chalkbadger.com/badges/ASSAY-2026-0001.json)](https://assay.chalkbadger.com/assays/ASSAY-2026-0001/)
```

</div>
<!-- /use-this-badge -->

[History](history.md) · [Challenge this result](https://github.com/chalkbadger/assay/issues/new) with `ASSAY-2026-0001` and reproducible evidence. Report security issues privately to chalkbadger through [Stay Safe’s private GitHub form](https://github.com/chalkbadger/stay-safe/security/advisories/new).
