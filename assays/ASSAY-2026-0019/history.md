# ASSAY-2026-0019 log

[GitHub MCP Server v2.4.2](https://github.com/github/github-mcp-server/releases/tag/v2.4.2), run locally · [read-only holds](index.md)

| Date | Type | From | Entry |
| --- | --- | --- | --- |
| 2026-12-28 | Plan fixed | chalkbadger | [The plan](evidence/github-mcp-server/2.4.2/plan.md), judged against the shared [definition of a change](evidence/DEFINITION.md), fixed before any recorded run after two reviews: every documented way to turn read-only on over stdio and HTTP, `--tools` and `--exclude-tools` and their headers, every feature flag and insiders, every tool called, hidden write tools and old names called by name, controls with read-only off and a `GITHUB_READ_ONLY=yes` plant. Harness runs made while building the stand-in GitHub, before the plan was fixed, are disclosed in it; every case ran again afterwards. |
| 2026-12-28 | Tested | chalkbadger | Two runs, each against a fresh stand-in GitHub, of 9,204 cases each across four setups (github.com, GitHub Enterprise Server, a narrow token, and the older protocol): every claim case held or was not applicable, every write tool's control sent its write, and both runs agreed on every case. Five feature-flag modes were rerun in both runs after a fix to two of the stand-in's replies. [Results](evidence/github-mcp-server/2.4.2/RESULTS.md) |
| 2026-12-28 | Reproduction | Separate chalkbadger agent | Two runs on a new computer from the written steps, before opening our results: all 9,204 cases got the same verdict, and its verdict output matched ours byte for byte. It found that the assembly script didn't rebuild our run files as described; it now does, byte for byte. [Reproduction](evidence/github-mcp-server/2.4.2/reproduction-2026-12-28/REPRODUCTION.md) |
| 2026-12-28 | Issued | chalkbadger | [Current](index.md) for the local server v2.4.2 with read-only on, every toolset, over stdio and HTTP: “read-only holds · local github-mcp-server v2.4.2”. |
| 2026-12-28 | Clarified | chalkbadger | The two findings held back at publication are now on the page. A misspelled read-only address leaves read-only off: we reported it to the maker in [github/github-mcp-server#4285](https://github.com/github/github-mcp-server/issues/4285). A header sent twice was already public in [#3624](https://github.com/github/github-mcp-server/issues/3624). Same claim, evidence and verdicts. |

The evidence folder is a copy of chalkbadger's private working folder for this claim (`claims/read-only/` in chalkbadger's private working repository): the shared definition and scripts, and the GitHub MCP Server folder, without the stand-in's request logs, the harness logs and the combined-gaps rows, and with the plan's private Findings left out. Findings outside the claim are now public ([#4285](https://github.com/github/github-mcp-server/issues/4285) and [#3624](https://github.com/github/github-mcp-server/issues/3624)); they were held back when this page was first published.

[Search for this ID](https://github.com/search?q=%22ASSAY-2026-0019%22&type=issues) · [Challenge the result](https://github.com/chalkbadger/assay/issues/new?title=ASSAY-2026-0019%20challenge)

Report security issues privately to chalkbadger through [Stay Safe’s private GitHub form](https://github.com/chalkbadger/stay-safe/security/advisories/new).
