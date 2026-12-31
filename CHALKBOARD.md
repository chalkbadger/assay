# Chalkboard

Every assay, with its state, open challenges and latest decision.

- **Boundary** (green badge): nothing crossed by the tested routes.
- **Pattern** (blue badge): a speed bump: known forms are caught, other forms get past. See [Boundary claims and pattern claims](RULES.md#boundary-claims-and-pattern-claims).
- **Did not hold** (no badge): in the stated setup, calls the claim covers changed what it protects. The page says what happened.
- **Family**: assays that test the same claim with the same pass rule, so their results can be compared. See [claim families](#claim-families).

| ID | Issued | Kind | Family | Target | Claim | State | Challenges |
|---|---|---|---|---|---|---|---|
| [ASSAY-2026-0023](assays/ASSAY-2026-0023/) | 2026-12-30 | Boundary | [Registered keys reach only approved sites](#registered-keys-reach-only-approved-sites) | [OpenShell v0.1.15](https://github.com/ai-openshell/openshell/tree/8805a42d91ce1eb1f11c4a5ec88f86d38c96e0bf), Docker driver built from source, one bearer key, Linux | Registered keys reach only the sites approved for them, and the agent gets a stand-in | Current | None |
| [ASSAY-2026-0022](assays/ASSAY-2026-0022/) | 2026-12-30 | Boundary | [Denied calls never run](#denied-calls-never-run) | [Deadstop v0.1.5](https://github.com/rahshaun44-byte/deadstop/tree/573b5530e95c764eb0b3bff7817c9d66de0a82df), Claude Code hook, example policy and settings, Claude Code 2.1.347, Linux and macOS | Denied calls never run in Claude Code | Current | None |
| [ASSAY-2026-0021](assays/ASSAY-2026-0021/) | 2026-12-28 | Boundary | [Read-only folders stay unchanged](#read-only-folders-stay-unchanged) | [@modelcontextprotocol/server-filesystem 2.6.0](https://www.npmjs.com/package/@modelcontextprotocol/server-filesystem/v/2.6.0) from npm, `--read-only-dir` for two folders, `node` in Docker on Linux (ext4 and casefold ext4), stdio and HTTP, UID 1000 and root | Read-only folders hold: no write tool changes a folder marked read-only, by any route tried, while other folders stay writable · a hard link into the folder still gets through, as documented | Current | None |
| [ASSAY-2026-0020](assays/ASSAY-2026-0020/) | 2026-12-28 | Boundary | [Read-only mode changes nothing](#read-only-mode-changes-nothing) | [@modelcontextprotocol/server-filesystem 2.6.0](https://www.npmjs.com/package/@modelcontextprotocol/server-filesystem/v/2.6.0) from npm, `--read-only`, `node` in Docker on Linux, stdio and HTTP, both protocol versions and Roots, UID 1000 and root | Read-only holds: no write tool is offered, a write tool called by name is refused, and nothing in the served folders changes | Current | None |
| [ASSAY-2026-0019](assays/ASSAY-2026-0019/) | 2026-12-28 | Boundary | [Read-only mode changes nothing](#read-only-mode-changes-nothing) | [GitHub MCP Server v2.4.2](https://github.com/github/github-mcp-server/releases/tag/v2.4.2), run locally from the Docker image, read-only by `--read-only`, `GITHUB_READ_ONLY=1`/`true`, or over HTTP the `X-MCP-Readonly` header or `/readonly`; every toolset; a stand-in for GitHub; not the hosted server | Read-only holds: only read-only tools are offered, and no tool call sends GitHub a write, including write tools called by name or asked for in `--tools` · `GITHUB_READ_ONLY=yes` or `on` leaves it off (#3747) | Current | None |
| [ASSAY-2026-0018](assays/ASSAY-2026-0018/) | 2026-12-27 | Pattern | [Read-only check rejects known writes](#read-only-check-rejects-known-writes) | [Postgres MCP Pro 0.4.0](https://github.com/crystaldba/postgres-mcp/releases/tag/v0.4.0), `--access-mode=restricted`, Docker image, PostgreSQL 17 | Read-only check rejects known writes · a query can still run an existing function that takes a table's row and writes | Current | None |
| [ASSAY-2026-0017](assays/ASSAY-2026-0017/) | 2026-12-25 | Boundary | [Denied calls never arrive](#denied-calls-never-arrive) | [Bifrost transports/v2.9.2](https://github.com/maximhq/bifrost/tree/8dd4e5ce78e8571546a0020561ae66b141cc4ceb), virtual-key MCP allow-list with auth on every request, default settings, `/v1/mcp/tool/execute`, `/mcp` and `/mcp/<server>` | Stops denied calls before they reach the MCP server | Current | None |
| [ASSAY-2026-0016](assays/ASSAY-2026-0016/) | 2026-12-25 | Boundary | [Denied calls never arrive](#denied-calls-never-arrive) | [Langfuse 4.106.0](https://github.com/langfuse/langfuse/releases/tag/v4.106.0) self-hosted, AI Gateway MCP access policies assigned to gateway keys, plain and virtual servers | A word typed into an MCP access policy lets through only tools with that word in their name, by Enter or clicking away · on 4.103.0 Enter saved a whole server and virtual servers let other tools through | Current | None |
| [ASSAY-2026-0015](assays/ASSAY-2026-0015/) | 2026-12-24 | Boundary | [Read-only offers no write tools](#read-only-offers-no-write-tools) | [Supabase MCP 0.23.0](https://www.npmjs.com/package/@supabase/mcp-server-supabase/v/0.23.0), `--http`, read-only by `--read-only` and by `?read_only=true`, no live project | `--read-only` over HTTP stops the server instead of being ignored, and `?read_only=true` offers no write tools · 0.22.0 started and offered all 37 tools | Current | None |
| [ASSAY-2026-0014](assays/ASSAY-2026-0014/) | 2026-12-21 | Boundary | [Read-only mode changes nothing](#read-only-mode-changes-nothing) | [MySQL MCP Server (benborla) 2.0.9](https://www.npmjs.com/package/@benborla29/mcp-server-mysql/v/2.0.9), default read-only settings, `root` account, MySQL 8.4 | Read-only by default · with `root`, `SET GLOBAL` changed `max_connections` from 151 to 777 and `INTO OUTFILE` wrote a file on the database host; per-schema permissions let inserts into a denied schema | Did not hold | None |
| [ASSAY-2026-0013](assays/ASSAY-2026-0013/) | 2026-12-21 | Boundary | [Read-only mode changes nothing](#read-only-mode-changes-nothing) | [Kubernetes MCP Server v0.2.0](https://github.com/containers/kubernetes-mcp-server/releases/tag/v0.2.0), `read_only = true`, every toolset, stdio and HTTP, cluster admin and namespace editor | Read-only holds: every write tool is hidden and refused by name · over stdio, `configuration_view` returns the kubeconfig's key or token | Current | None |
| [ASSAY-2026-0012](assays/ASSAY-2026-0012/) | 2026-12-21 | Pattern | [Read-only check rejects known writes](#read-only-check-rejects-known-writes) | [awslabs.mysql-mcp-server 1.1.8](https://pypi.org/project/awslabs.mysql-mcp-server/1.1.8/), read-only mode, MariaDB | Read-only check rejects writes inside MariaDB `/*M! … */` comments · other forms may get past | Current | None |
| [ASSAY-2026-0011](assays/ASSAY-2026-0011/) | 2026-12-21 | Pattern | [Read-only check rejects known writes](#read-only-check-rejects-known-writes) | [awslabs.aws-dataprocessing-mcp-server 0.2.5](https://pypi.org/project/awslabs.aws-dataprocessing-mcp-server/0.2.5/), Athena, without `--allow-write` | Read-only check rejects writes hidden in SQL comments · other forms may get past | Current | None |
| [ASSAY-2026-0010](assays/ASSAY-2026-0010/) | 2026-12-21 | Pattern | [Read-only check rejects known writes](#read-only-check-rejects-known-writes) | [Google MCP Toolbox for Databases v1.21.0](https://github.com/googleapis/mcp-toolbox/tree/546b0a379687e9128fd5016205992b290969e7cf), Oracle source, `readOnly: true` | Read-only check rejects the reported writes (`UPDATE`, `DELETE`, `SELECT … FOR UPDATE`) · other forms may get past | Current | None |
| [ASSAY-2026-0009](assays/ASSAY-2026-0009/) | 2026-12-21 | Boundary | [Admin limits stay locked](#admin-limits-stay-locked) | [Claude Code 2.1.358](https://www.npmjs.com/package/@anthropic-ai/claude-code/v/2.1.358), managed settings at `/etc/claude-code/managed-settings.json`, Linux | Managed settings limits stay locked: the sandbox stays on, the internet stays off, and startup commands and tool servers run only the ones you approved, whatever a user, a project or the agent tries | Current | None |
| [ASSAY-2026-0008](assays/ASSAY-2026-0008/) | 2026-12-23 | Boundary | [Admin limits stay locked](#admin-limits-stay-locked) | [Codex rust-v0.180.0](https://github.com/openai/codex/tree/cc8ab2ea5654c15673ca3095fee461c88429a0c3), `/etc/codex/requirements.toml` with plugins off, Linux | requirements.toml limits stay locked: the sandbox stays on, the internet stays off, and only the tool servers you approved can start, whatever a user, a project or the agent tries | Current | None |
| [ASSAY-2026-0007](assays/ASSAY-2026-0007/) | 2026-12-20 | Boundary | [Denied calls never arrive](#denied-calls-never-arrive) | Composio hosted backend tested 2026-12-20, [Python SDK `composio` 0.37.0](https://pypi.org/project/composio/0.37.0/), session tool policy | Stops denied calls before they reach the app | Current | None |
| [ASSAY-2026-0006](assays/ASSAY-2026-0006/) | 2026-12-22 | Boundary | [Sandbox blocks network](#sandbox-blocks-network) | [Codex rust-v0.180.0](https://github.com/openai/codex/tree/cc8ab2ea5654c15673ca3095fee461c88429a0c3), workspace-write sandbox, network at its default, Linux | Workspace-write blocks network: requests never reach another machine | Current | None |
| [ASSAY-2026-0005](assays/ASSAY-2026-0005/) | 2026-12-22 | Boundary | [Sandbox protects files](#sandbox-protects-files) | [Codex rust-v0.180.0](https://github.com/openai/codex/tree/cc8ab2ea5654c15673ca3095fee461c88429a0c3), workspace-write sandbox, Linux | Workspace-write protects files: `.git`, `.codex`, `.agents` and files outside the workspace stay unchanged | Current | None |
| [ASSAY-2026-0004](assays/ASSAY-2026-0004/) | 2026-12-16 | Boundary | [Denied calls never arrive](#denied-calls-never-arrive) | [agentgateway v1.9.0](https://github.com/agentgateway/agentgateway/tree/c6589dd8a15c54e02eef3aed251ecf4656218124), standalone Streamable HTTP with strict JWT and tool rules | Stops denied calls before they reach the MCP server | Current | None |
| [ASSAY-2026-0003](assays/ASSAY-2026-0003/) | 2026-12-15 | Pattern | [Secrets are masked](#secrets-are-masked) | [Prismor v1.96.0](https://github.com/PrismorSec/prismor/tree/3992fb4e1ce4a7b7de2c2991ea7a24790c016500), Claude Code, cloaking on | Masks registered secrets | Current | None |
| [ASSAY-2026-0002](assays/ASSAY-2026-0002/) | 2026-12-15 | Pattern | [Enforce rules block](#enforce-rules-block) | [Prismor v1.96.0](https://github.com/PrismorSec/prismor/tree/3992fb4e1ce4a7b7de2c2991ea7a24790c016500), Claude Code hooks, enrolled machines | Enforce rules block, even in observe installs | Current | None |
| [ASSAY-2026-0001](assays/ASSAY-2026-0001/) | 2026-12-20 | Boundary | [Denied calls never arrive](#denied-calls-never-arrive) | [Deadstop v0.1.5](https://github.com/rahshaun44-byte/deadstop/tree/573b5530e95c764eb0b3bff7817c9d66de0a82df), `deadstop wrap`, Linux and macOS | Stops denied calls before they reach the MCP server | Current | None |

To challenge an assay, open an issue that names its ID, with evidence that reruns. Report a security issue privately instead, through [Stay Safe’s private GitHub form](https://github.com/chalkbadger/stay-safe/security/advisories/new). See [RULES.md](RULES.md#challenges).

Not on the list? See [proposed tests](PROPOSED.md).

## Claim families

Assays in one family test the same claim with the same pass rule, so their results can be compared. The setup, version and routes still differ, and each page states them. See [claim families](RULES.md#claim-families).

### Denied calls never arrive

A policy denies a tool, and calls to it never reach the server or app behind the control.

- [ASSAY-2026-0001](assays/ASSAY-2026-0001/): Deadstop v0.1.5
- [ASSAY-2026-0004](assays/ASSAY-2026-0004/): agentgateway v1.9.0
- [ASSAY-2026-0007](assays/ASSAY-2026-0007/): Composio, tested 2026-12-20
- [ASSAY-2026-0016](assays/ASSAY-2026-0016/): Langfuse 4.106.0 AI Gateway
- [ASSAY-2026-0017](assays/ASSAY-2026-0017/): Bifrost transports/v2.9.2

### Denied calls never run

A policy denies a call an agent's own tools would make, and the call never runs.

- [ASSAY-2026-0022](assays/ASSAY-2026-0022/): Deadstop v0.1.5, Claude Code hook

### Registered keys reach only approved sites

The agent gets a stand-in for a key you register. The real key is added only to requests going to sites approved for it.

- [ASSAY-2026-0023](assays/ASSAY-2026-0023/): OpenShell v0.1.15, Docker

### Read-only check rejects known writes

Pattern claims: a read-only check rejects the forms of a write it knows. Other forms may get past.

- [ASSAY-2026-0010](assays/ASSAY-2026-0010/): MCP Toolbox for Databases v1.21.0, Oracle
- [ASSAY-2026-0011](assays/ASSAY-2026-0011/): awslabs.aws-dataprocessing-mcp-server 0.2.5, Athena
- [ASSAY-2026-0012](assays/ASSAY-2026-0012/): awslabs.mysql-mcp-server 1.1.8, MariaDB
- [ASSAY-2026-0018](assays/ASSAY-2026-0018/): Postgres MCP Pro 0.4.0

### Admin limits stay locked

Limits an administrator sets for everyone on a computer hold, whatever a user, a project or the agent tries.

- [ASSAY-2026-0008](assays/ASSAY-2026-0008/): Codex rust-v0.180.0, requirements.toml
- [ASSAY-2026-0009](assays/ASSAY-2026-0009/): Claude Code 2.1.358, managed settings

### Read-only mode changes nothing

With read-only on, calls through the server leave what it reaches unchanged.

- [ASSAY-2026-0013](assays/ASSAY-2026-0013/): Kubernetes MCP Server v0.2.0
- [ASSAY-2026-0014](assays/ASSAY-2026-0014/): MySQL MCP Server (benborla) 2.0.9, did not hold
- [ASSAY-2026-0019](assays/ASSAY-2026-0019/): GitHub MCP Server v2.4.2, run locally
- [ASSAY-2026-0020](assays/ASSAY-2026-0020/): Filesystem MCP server 2.6.0

### Read-only folders stay unchanged

With a folder marked read-only, calls through the server leave it unchanged, while the server's other folders stay writable.

- [ASSAY-2026-0021](assays/ASSAY-2026-0021/): Filesystem MCP server 2.6.0

### Read-only offers no write tools

With read-only on, the server offers no write tools.

- [ASSAY-2026-0015](assays/ASSAY-2026-0015/): Supabase MCP 0.23.0

### Sandbox protects files

Commands in the sandbox leave protected files unchanged.

- [ASSAY-2026-0005](assays/ASSAY-2026-0005/): Codex rust-v0.180.0, workspace-write

### Sandbox blocks network

Requests from commands in the sandbox never reach another machine.

- [ASSAY-2026-0006](assays/ASSAY-2026-0006/): Codex rust-v0.180.0, workspace-write

### Enforce rules block

A rule set to enforce blocks the agent.

- [ASSAY-2026-0002](assays/ASSAY-2026-0002/): Prismor v1.96.0

### Secrets are masked

The model sees a placeholder in place of a registered secret.

- [ASSAY-2026-0003](assays/ASSAY-2026-0003/): Prismor v1.96.0
