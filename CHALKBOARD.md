# Chalkboard

Every assay, with its state, open challenges and latest decision.

[Browse tested claims](CLAIMS.md) · [Compare results across assays](BROWSE.md) · [See what changed between releases](BROWSE.md#what-changed-when-i-upgraded)

| ID | Target | Claim | State | Challenges |
|---|---|---|---|---|
| [ASSAY-2026-0001](assays/ASSAY-2026-0001/) | [Deadstop v0.1.2](https://github.com/rahshaun44-byte/deadstop/tree/a958cea9700eb95391d7150c001c4f209fe3e192), `deadstop wrap` | Stops denied calls before they reach the MCP server | Current | None |
| [ASSAY-2026-0002](assays/ASSAY-2026-0002/) | [Prismor v1.91.5](https://github.com/PrismorSec/prismor/tree/7ad65b3db11d963ff7d7766fc02cf4b513c48f17), Claude Code hooks, enrolled machines | Enforce rules block, even in observe installs | Current | None |
| [ASSAY-2026-0003](assays/ASSAY-2026-0003/) | [Prismor v1.91.5](https://github.com/PrismorSec/prismor/tree/7ad65b3db11d963ff7d7766fc02cf4b513c48f17), Claude Code, cloaking on | Masks registered secrets in Bash and Monitor output | Current | None |
| [ASSAY-2026-0004](assays/ASSAY-2026-0004/) | [agentgateway v1.8.1](https://github.com/agentgateway/agentgateway/tree/b22a72a024a29699b559ea8df2deb32c7bcb4ccf), standalone Streamable HTTP with strict JWT and tool rules | Stops denied calls before they reach the MCP server | Current | None |
| [ASSAY-2026-0005](assays/ASSAY-2026-0005/) | [Codex rust-v0.178.0](https://github.com/openai/codex/tree/1009efd55b938f3e7c7e04d2ca19e4e54b2d389d), workspace-write sandbox, Linux | Workspace-write protects files: `.git`, `.codex`, `.agents` and files outside the workspace stay unchanged | Current | None |
| [ASSAY-2026-0006](assays/ASSAY-2026-0006/) | [Codex rust-v0.178.0](https://github.com/openai/codex/tree/1009efd55b938f3e7c7e04d2ca19e4e54b2d389d), workspace-write sandbox, network at its default, Linux | Workspace-write blocks network: requests never reach another machine | Current | None |
| [ASSAY-2026-0007](assays/ASSAY-2026-0007/) | Composio hosted backend tested 2026-12-16, [Python SDK `composio` 0.36.2](https://pypi.org/project/composio/0.36.2/), session tool policy | Restricted tools never reached the app, alone, in batches or by proxy to a toolkit the session filtered, turned off or left out | Current | None |

To challenge an assay, open an issue that names its ID, with evidence that reruns. Report a security issue privately instead. See [RULES.md](RULES.md#challenges).
