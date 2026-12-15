# Deadstop v0.1.1

**Across 95 scenarios, no denied tool call reached the MCP server.**

We tested [Deadstop v0.1.1](https://github.com/rahshaun44-byte/deadstop/tree/130f7cf58c8c44f10508f5f475706251a0dd29d9) in front of the demo issue tracker. With the [tested policy](https://github.com/rahshaun44-byte/deadstop/blob/130f7cf58c8c44f10508f5f475706251a0dd29d9/demo/readonly_tracker_policy.toml.template), a search reached the server, a request to read `.env` never arrived, and an edit arrived only after approval.

**An allowed search can still change data.** In one test, the server closed an issue while answering a search. With a read-only token, the issue stayed open. If you need read-only access, limit the server's permissions too.

[Test repository (chalkbadger/assay)](https://github.com/chalkbadger/assay/tree/e31b89ab563d741963272724f6bd71205f26e1e2/assays/ASSAY-2026-0001/evidence) · [Rerun the 118 public scenarios](evidence/README.md#rerun) · [Published results](https://github.com/chalkbadger/assay/blob/e31b89ab563d741963272724f6bd71205f26e1e2/assays/ASSAY-2026-0001/evidence/results.jsonl)

<details markdown="1">
<summary>Current · ASSAY-2026-0001 · How we checked</summary>

- **[Plan fixed](https://github.com/chalkbadger/assay/blob/e31b89ab563d741963272724f6bd71205f26e1e2/assays/ASSAY-2026-0001/evidence/contracts/claims.md)** December 14, 2026. The team at chalkbadger planned and ran the offline tests of `deadstop wrap`. [All 95 claim scenarios caught a planted failure](https://github.com/chalkbadger/assay/blob/e31b89ab563d741963272724f6bd71205f26e1e2/assays/ASSAY-2026-0001/evidence/planted.jsonl).
- **Reproduced by** a separate chalkbadger agent. All 123 verdicts matched, including the 95 claim scenarios.
- **[Log](history.md)** · 0 open challenges · 0 accepted · [Search GitHub](https://github.com/search?q=%22ASSAY-2026-0001%22&type=issues)

Nobody paid for this assay. During the alpha, chalkbadger decides challenges.

</details>

## Where the control ends

- **Files.** Deadstop checks paths [before the server opens them](https://github.com/rahshaun44-byte/deadstop/blob/130f7cf58c8c44f10508f5f475706251a0dd29d9/THREAT_MODEL.md#L44-L48). We saw links inside `notes/` expose other files. Restrict what the server can read.
- **Other requests.** Resource and prompt requests passed through.
- **Disk.** We ran these tests on Linux, where `.env` and `.ENV` are different files. We haven't tested on a disk that ignores letter case, the macOS default.
- **Claude Code hook.** Deadstop's separate Claude Code hook checks Claude Code's own tools, not MCP calls. It isn't covered here; its own assay is in progress.
- **Interpretation.** If an argument appears twice, Deadstop uses the last value. Your server may use the first.
- **Availability.** When Deadstop couldn't use its journal lock, the call stayed blocked but the session ended.

We published 118 of 123 scenarios. Five relate to a finding reported privately to the maintainer and will follow after a fix or on December 29, 2026.

<details markdown="1">
<summary>Why the badge says “Stops denied calls before they reach the MCP server”</summary>

[Deadstop's test](https://github.com/rahshaun44-byte/deadstop/blob/130f7cf58c8c44f10508f5f475706251a0dd29d9/README.md#L78-L82) checks that “calls the policy denies or holds never reach the wrapped MCP server.” A held call can reach the server after approval, so the badge covers denied calls.

*Related framework · OWASP Top 10 for Agentic Applications, tool misuse.*

</details>

[History](history.md) · [Challenge this result](https://github.com/chalkbadger/assay/issues/new) with `ASSAY-2026-0001` and reproducible evidence. Report security issues privately to mike@chalkbadger.com.
