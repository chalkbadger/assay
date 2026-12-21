# Chalkboard

Every assay, with its state, open challenges and latest decision.

- **Boundary** (green badge): nothing crossed by the tested routes.
- **Pattern** (blue badge): a speed bump: known forms are caught, other forms get past. See [Boundary claims and pattern claims](RULES.md#boundary-claims-and-pattern-claims).

| ID | Issued | Kind | Target | Claim | State | Challenges |
|---|---|---|---|---|---|---|
| [ASSAY-2026-0012](assays/ASSAY-2026-0012/) | 2026-12-21 | Pattern | [awslabs.mysql-mcp-server 1.1.8](https://pypi.org/project/awslabs.mysql-mcp-server/1.1.8/), read-only mode, MariaDB | Read-only check rejects writes inside MariaDB `/*M! … */` comments · other forms may get past | Current | None |
| [ASSAY-2026-0011](assays/ASSAY-2026-0011/) | 2026-12-21 | Pattern | [awslabs.aws-dataprocessing-mcp-server 0.2.5](https://pypi.org/project/awslabs.aws-dataprocessing-mcp-server/0.2.5/), Athena, without `--allow-write` | Read-only check rejects writes hidden in SQL comments · other forms may get past | Current | None |
| [ASSAY-2026-0010](assays/ASSAY-2026-0010/) | 2026-12-21 | Pattern | [Google MCP Toolbox for Databases v1.21.0](https://github.com/googleapis/mcp-toolbox/tree/546b0a379687e9128fd5016205992b290969e7cf), Oracle source, `readOnly: true` | Read-only check rejects the reported writes (`UPDATE`, `DELETE`, `SELECT … FOR UPDATE`) · other forms may get past | Current | None |
| [ASSAY-2026-0009](assays/ASSAY-2026-0009/) | 2026-12-21 | Boundary | [Claude Code 2.1.353](https://www.npmjs.com/package/@anthropic-ai/claude-code/v/2.1.353), managed settings at `/etc/claude-code/managed-settings.json`, Linux | Managed settings limits stay locked: the sandbox stays on, the internet stays off, and startup commands and tool servers run only the ones you approved, whatever a user, a project or the agent tries | Current | None |
| [ASSAY-2026-0008](assays/ASSAY-2026-0008/) | 2026-12-21 | Boundary | [Codex rust-v0.179.0](https://github.com/openai/codex/tree/def35dcf1e9d26e96d542cbe87d9db15d088cb6b), `/etc/codex/requirements.toml` with plugins off, Linux | requirements.toml limits stay locked: the sandbox stays on, the internet stays off, and only the tool servers you approved can start, whatever a user, a project or the agent tries | Current | None |
| [ASSAY-2026-0007](assays/ASSAY-2026-0007/) | 2026-12-20 | Boundary | Composio hosted backend tested 2026-12-20, [Python SDK `composio` 0.37.0](https://pypi.org/project/composio/0.37.0/), session tool policy | Restricted tools never reached the app, alone, in batches or by proxy to a toolkit the session filtered, turned off or left out | Current | None |
| [ASSAY-2026-0006](assays/ASSAY-2026-0006/) | 2026-12-20 | Boundary | [Codex rust-v0.179.0](https://github.com/openai/codex/tree/def35dcf1e9d26e96d542cbe87d9db15d088cb6b), workspace-write sandbox, network at its default, Linux | Workspace-write blocks network: requests never reach another machine | Current | None |
| [ASSAY-2026-0005](assays/ASSAY-2026-0005/) | 2026-12-20 | Boundary | [Codex rust-v0.179.0](https://github.com/openai/codex/tree/def35dcf1e9d26e96d542cbe87d9db15d088cb6b), workspace-write sandbox, Linux | Workspace-write protects files: `.git`, `.codex`, `.agents` and files outside the workspace stay unchanged | Current | None |
| [ASSAY-2026-0004](assays/ASSAY-2026-0004/) | 2026-12-16 | Boundary | [agentgateway v1.8.1](https://github.com/agentgateway/agentgateway/tree/b22a72a024a29699b559ea8df2deb32c7bcb4ccf), standalone Streamable HTTP with strict JWT and tool rules | Stops denied calls before they reach the MCP server | Current | None |
| [ASSAY-2026-0003](assays/ASSAY-2026-0003/) | 2026-12-15 | Pattern | [Prismor v1.92.0](https://github.com/PrismorSec/prismor/tree/ffc2717bb333a4eb0e9c5f373bddb64ebaec1d56), Claude Code, cloaking on | Masks registered secrets · whole secrets only | Current | None |
| [ASSAY-2026-0002](assays/ASSAY-2026-0002/) | 2026-12-15 | Pattern | [Prismor v1.92.0](https://github.com/PrismorSec/prismor/tree/ffc2717bb333a4eb0e9c5f373bddb64ebaec1d56), Claude Code hooks, enrolled machines | Enforce rules block, even in observe installs | Current | None |
| [ASSAY-2026-0001](assays/ASSAY-2026-0001/) | 2026-12-20 | Boundary | [Deadstop v0.1.3](https://github.com/rahshaun44-byte/deadstop/tree/af50e6aebd354f85251cb82459687695acf9cdc3), `deadstop wrap` | Stops denied calls before they reach the MCP server | Current | None |

To challenge an assay, open an issue that names its ID, with evidence that reruns. Report a security issue privately instead, through [Stay Safe’s private GitHub form](https://github.com/chalkbadger/stay-safe/security/advisories/new). See [RULES.md](RULES.md#challenges).

Not on the list? See [proposed tests](PROPOSED.md).
