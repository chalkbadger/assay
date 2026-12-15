# Deadstop v0.1.2

**Across 100 scenarios, no denied tool call reached the MCP server.**

We tested [Deadstop v0.1.2](https://github.com/rahshaun44-byte/deadstop/tree/a958cea9700eb95391d7150c001c4f209fe3e192) in front of the demo issue tracker. With the [tested policy](https://github.com/rahshaun44-byte/deadstop/blob/a958cea9700eb95391d7150c001c4f209fe3e192/demo/readonly_tracker_policy.toml.template), a search reached the server, a request to read `.env` never arrived, and an edit arrived only after approval.

**An allowed search can still change data.** In one test, the server closed an issue while answering a search. With a read-only token, the issue stayed open. If you need read-only access, limit the server's permissions too.

[Evidence](evidence/) · [Rerun the 123 scenarios](evidence/README.md#rerun) · [Results](evidence/results.jsonl)

<details markdown="1">
<summary>Current · ASSAY-2026-0001 · How we checked</summary>

- **[Plan fixed](evidence/contracts/claims.md)** December 14, 2026, and changed for v0.1.2 on December 15, 2026, before any v0.1.2 run: five method-name scenarios moved from scope to the claim, and the eight duplicate-key scope scenarios now expect a refusal, as the v0.1.2 commit message describes. The team at chalkbadger planned and ran the offline tests of `deadstop wrap`. [All 100 claim scenarios caught a planted failure](evidence/planted.jsonl).
- **Tested on v0.1.2** (commit `a958cea`), December 15, 2026, offline in a container with networking off: 123 of 123 as planned. Run twice; identical. The v0.1.1 results, all 123 scenarios, are kept under [`evidence/results/v0.1.1/`](evidence/results/v0.1.1/).
- **Reproduced by** a separate chalkbadger agent with no prior context, on v0.1.0, v0.1.1 and v0.1.2: all 123 verdicts matched each time; on v0.1.2 the planted-failure table was byte-identical.
- **[Log](history.md)** · 0 open challenges · 0 accepted · [Search GitHub](https://github.com/search?q=%22ASSAY-2026-0001%22&type=issues)

Nobody paid for this assay. During the alpha, chalkbadger decides challenges.

</details>

## Where the control ends

- **Files.** Deadstop checks paths [before the server opens them](https://github.com/rahshaun44-byte/deadstop/blob/a958cea9700eb95391d7150c001c4f209fe3e192/THREAT_MODEL.md#L44-L48). We saw links inside `notes/` expose other files. Restrict what the server can read.
- **Other requests.** Resource and prompt requests passed through to the server without a policy check. Deadstop's README and threat model don't list the methods it forwards; its code does (`PASSTHROUGH_REQUESTS` in `proxy.py`), so this is what we saw and what the code says, not a documented claim. Misspelled tool-call methods are now refused and are part of the claim above.
- **Disk.** We ran these tests on Linux, where `.env` and `.ENV` are different files. We haven't tested on a disk that ignores letter case, the macOS default. v0.1.2's letter-case change applies to deny and hold rules; the tested policy only allows `notes/*` and denies everything else, and its allow rules still match letter case exactly.
- **Claude Code hook.** Deadstop's separate Claude Code hook checks Claude Code's own tools, not MCP calls. It isn't covered here; its own assay is in progress.
- **Interpretation.** v0.1.2 refused all eight tested requests that repeated a key, so a server that reads the first value never saw one.
- **Availability.** When Deadstop couldn't use its journal lock, the call stayed blocked but the session ended.

<details markdown="1">
<summary>Why the badge says “Stops denied calls before they reach the MCP server”</summary>

[Deadstop's test](https://github.com/rahshaun44-byte/deadstop/blob/a958cea9700eb95391d7150c001c4f209fe3e192/README.md#L78-L82) checks that “calls the policy denies or holds never reach the wrapped MCP server.” A held call can reach the server after approval, so the badge covers denied calls.

*Related framework · OWASP Top 10 for Agentic Applications, tool misuse.*

</details>

[History](history.md) · [Challenge this result](https://github.com/chalkbadger/assay/issues/new) with `ASSAY-2026-0001` and reproducible evidence. Report security issues privately to mike@chalkbadger.com.
