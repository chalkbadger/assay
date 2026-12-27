# Supabase MCP 0.22.0: --read-only with --http

Run 2026-12-21 on a fresh Linux cloud computer, `@supabase/mcp-server-supabase@0.22.0` from npm, `@modelcontextprotocol/sdk` client (`list-tools.mjs`). No Supabase project or real token: the check is which tools the server offers. No write was sent.

| Setup | Tools offered | Write tools offered |
|---|---|---|
| stdio, `--read-only` (control) | 23 | none |
| stdio, no flag (control) | 37 | 10 |
| `--http --read-only`, plain URL (reported route), runs 1–3 | 37 | 10: apply_migration, create_branch, create_project, delete_branch, deploy_edge_function, merge_branch, pause_project, rebase_branch, reset_branch, restore_project |
| `--http`, URL `?read_only=true`, runs 1–3 | 23 | none |

All 3 runs agree. The server printed no warning that `--read-only` was ignored (log: listening line, then requests only).

Rerun: `npm i @supabase/mcp-server-supabase@0.22.0 @modelcontextprotocol/sdk`, then `node list-tools.mjs stdio --read-only`, and `mcp-server-supabase --http --read-only --http-token T` with `node list-tools.mjs http http://localhost:3111/mcp T`.
