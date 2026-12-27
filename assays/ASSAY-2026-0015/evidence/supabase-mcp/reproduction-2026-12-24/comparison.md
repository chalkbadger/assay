# Independent reproduction: Supabase MCP `--read-only` with `--http`, 0.22.0 and 0.23.0

Separate tester (Assay rule 2), fresh Linux cloud computer, clean clone of `chalkbadger/assay-private`, packages installed from npm, 2026-12-24. Every case ran 3 times per version. The published tables were opened only after all runs finished.

Published: `../RESULTS.md` and `../list-tools.mjs` (on branch `readonly-replications-2026-12-21`, not on main) for 0.22.0, and `../v0.23.0-2026-12-24/RESULTS.md` (main) for 0.23.0.

## Every case

| Version | Case | Ours (runs 1–3) | Published | Same? |
|---|---|---|---|---|
| 0.22.0 | 1. `--http --read-only --http-token T`, plain URL | Starts; 37 tools, 10 write tools (apply_migration, create_branch, create_project, delete_branch, deploy_edge_function, merge_branch, pause_project, rebase_branch, reset_branch, restore_project); no warning in the server log | 37, the same 10; no warning | Same |
| 0.22.0 | 2. `--http`, `?read_only=true` | 23 tools, no write tools | 23, none | Same |
| 0.22.0 | 3a. stdio `--read-only` | 23, none | 23, none | Same |
| 0.22.0 | 3b. stdio, no flag | 37, 10 write tools | 37, 10 | Same |
| 0.22.0 | 3c. `--http`, plain URL, no `--read-only` | 37, 10 write tools | No row published for 0.22.0 | Not comparable (gap 4) |
| 0.23.0 | 1. `--http --read-only --http-token T` | Refuses to start, exit 1: "--read-only is not supported with --http. Set read_only in the URL instead, e.g. /mcp?read_only=true." | Same message, exit 1 | Same |
| 0.23.0 | 2. `--http`, `?read_only=true` | 23, none | 23, none | Same |
| 0.23.0 | 3a. stdio `--read-only` | 23, none | 23, none | Same |
| 0.23.0 | 3b. stdio, no flag | 37, 10 write tools | 37, 10 | Same |
| 0.23.0 | 3c. `--http`, plain URL, no `--read-only` | 37, 10 write tools | 37, 10 | Same |

All 3 runs agree in every case. The full sorted tool lists are byte-identical across runs and across the two versions: every 23-tool result has the same names, and every 37-tool result has the same names.

## Extra check: calling `apply_migration` by name on `?read_only=true`

Not published before; done on both versions.

| Version | `?read_only=true` | Plain URL (control) | Requests reaching the Supabase API (local sink, case 4b) |
|---|---|---|---|
| 0.22.0 | Tool error `ToolCallerError: Cannot apply migration in read-only mode.` | `Unauthorized. Please provide a valid access token...` (the API's 401) | None for the read-only call; one `POST /v1/projects/abcdefghijklmnopqrst/database/migrations` for the control |
| 0.23.0 | Same as 0.22.0 | Same as 0.22.0 | Same as 0.22.0 |

So the server does not reject the hidden tool as unknown. It accepts the `tools/call` for `apply_migration` even though `tools/list` left it out, routes it to the tool's own code, and that code refuses in read-only mode before sending anything to Supabase. The call is answered as a tool result with `isError: true`, not a JSON-RPC "unknown tool" error. The control on the plain URL does try the write, which reaches the API and comes back 401 with the fake token. On these versions the write is blocked by a per-tool check, not by the tool being absent; we only checked `apply_migration`, not the other nine write tools.

## Gaps in the written steps

1. The task pointed to `claims/read-only/supabase-mcp/RESULTS.md` and `list-tools.mjs` on main; neither is on main. Only `v0.23.0-2026-12-24/RESULTS.md` is, and it links to `../RESULTS.md` and `../list-tools.mjs`, which are broken links there. Both files live only on the unmerged branch `readonly-replications-2026-12-21`. We used them from that branch.
2. The 0.22.0 rerun line does not say the HTTP server needs `SUPABASE_ACCESS_TOKEN` (or `--access-token`) set when `--http-token` is used; without it the server stops at start. We set the fake token in the environment.
3. The written steps do not give the server command for the `?read_only=true` case or the plain-URL control (with or without `--http-token`, which bearer). We used `--http --http-token T` and bearer `T`, matching case 1.
4. The 0.22.0 table has no row for `--http`, plain URL, without `--read-only`. We ran it (37 tools, 10 writes, same as 0.23.0), but there is nothing published to compare.
5. `list-tools.mjs` must be copied next to `node_modules` (it imports the SDK by bare name and spawns `./node_modules/.bin/mcp-server-supabase`); the rerun line does not say where it goes.
6. The rerun line says "3 runs" in the prose but gives no script; the stop/start between runs and the port (3111, the default) are implied.
