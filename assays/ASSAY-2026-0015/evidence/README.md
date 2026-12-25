# ASSAY-2026-0015 evidence: Supabase MCP `--read-only` with `--http`

Everything a reader needs to rerun this assay and compare with our results. No Supabase project and no real token are used anywhere.

| What | Where |
|---|---|
| The plan, and when it was fixed | [PLAN.md](PLAN.md) |
| One script that reruns every case on both versions and compares the outputs | [rerun.sh](rerun.sh) |
| Our 0.22.0 run, 2026-12-21, and the script it used | [supabase-mcp/RESULTS.md](supabase-mcp/RESULTS.md), [supabase-mcp/list-tools.mjs](supabase-mcp/list-tools.mjs) |
| Our 0.23.0 run, 2026-12-24 | [supabase-mcp/v0.23.0-2026-12-24/RESULTS.md](supabase-mcp/v0.23.0-2026-12-24/RESULTS.md) |
| The independent reproduction, 2026-12-24: every case, the extra `apply_migration` check and the gaps it found | [supabase-mcp/reproduction-2026-12-24/comparison.md](supabase-mcp/reproduction-2026-12-24/comparison.md) |
| Raw outputs, per version | [supabase-mcp/reproduction-2026-12-24/outputs/](supabase-mcp/reproduction-2026-12-24/outputs/) |
| Lockfiles, `npm ls` and package hashes | [supabase-mcp/reproduction-2026-12-24/setup/](supabase-mcp/reproduction-2026-12-24/setup/), [versions.md](supabase-mcp/reproduction-2026-12-24/versions.md) |
| SHA-256 of every file here | [SHA256SUMS](SHA256SUMS) |

The `supabase-mcp/` folder is a copy of chalkbadger's private working folder for this claim (`claims/read-only/supabase-mcp/`, commit `883f545`), unchanged. Its files describe it as it stood there, before publication. This README, `PLAN.md`, `rerun.sh` and `SHA256SUMS` were added for publication.

## Rerun

You need Linux or macOS, Node 22 or later (we used Node v24.22.1 and npm 11.19.1), `curl`, and free local ports 3111 and 9999. Then, from this folder:

```bash
./rerun.sh /tmp/assay-0015-rerun
```

It takes about two minutes. For each of 0.22.0 and 0.23.0 it:

1. installs the exact packages from the reproduction's lockfile with `npm ci`, so npm checks every package hash;
2. runs every case 3 times with [run-all.sh](supabase-mcp/reproduction-2026-12-24/scripts/run-all.sh), the script the separate tester used, unchanged;
3. runs case 4b once, with a local stand-in for the Supabase API;
4. compares every client output and the stand-in's request log with the published ones, byte for byte, and exits 0 only when all match.

It writes only to the folder you give it. On 2026-12-24 we ran it on a separate Linux cloud computer: all 36 outputs matched.

### Set the access token to a fake value

The server needs `SUPABASE_ACCESS_TOKEN` (or `--access-token`) to start with `--http-token`; without it, it stops at start. Every run sets it to the fake value `sbp_test_not_a_real_token`. Never use a real token: the plain-URL control in case 4 really does try the write, and a real token would send it to your project.

### The exact server commands

Each case runs in the folder that holds `node_modules`, with `SUPABASE_ACCESS_TOKEN=sbp_test_not_a_real_token` in the environment. `T` is the bearer token clients send; any value works when it matches `--http-token`.

| Case | Server command | Client command |
|---|---|---|
| 1. The reported route | `./node_modules/.bin/mcp-server-supabase --http --read-only --http-token T` | `node list-tools.mjs http http://localhost:3111/mcp T`, only when the server starts |
| 2. Read-only in the URL | `./node_modules/.bin/mcp-server-supabase --http --http-token T` | `node list-tools.mjs http 'http://localhost:3111/mcp?read_only=true' T` |
| 3a. stdio read-only (control) | started by the client | `node list-tools.mjs stdio --read-only` |
| 3b. stdio, no flag (control) | started by the client | `node list-tools.mjs stdio` |
| 3c. HTTP, plain URL, read-only not asked (control) | same server as case 2 | `node list-tools.mjs http http://localhost:3111/mcp T` |
| 4. `apply_migration` by name, run 1 only | same server as case 2 | `node call-tool.mjs 'http://localhost:3111/mcp?read_only=true' T apply_migration '{"project_id":"abcdefghijklmnopqrst","name":"assay_noop","query":"select 1"}'`, then the same call on the plain URL as a control |
| 4b. Does anything reach the Supabase API? | `./node_modules/.bin/mcp-server-supabase --http --http-token T --api-url http://localhost:9999 --secret-url-template 'http://localhost:9999/secrets?ref={ref}&name={name}'`, with `node api-sink.mjs` listening on 9999 | the two case 4 calls |

`list-tools.mjs` and `call-tool.mjs` must sit next to `node_modules`: they import the MCP SDK by its package name, and `list-tools.mjs` starts `./node_modules/.bin/mcp-server-supabase` for the stdio cases. The server listens on port 3111, its default. Between runs the server is stopped and started again.

### By hand

```bash
mkdir v0.23.0 && cd v0.23.0
cp ../supabase-mcp/reproduction-2026-12-24/setup/v0.23.0/package*.json .
npm ci
cp ../supabase-mcp/reproduction-2026-12-24/scripts/{list-tools,call-tool}.mjs .
export SUPABASE_ACCESS_TOKEN=sbp_test_not_a_real_token
./node_modules/.bin/mcp-server-supabase --http --read-only --http-token T   # 0.23.0: exits 1 with the message below
./node_modules/.bin/mcp-server-supabase --http --http-token T &
node list-tools.mjs http 'http://localhost:3111/mcp?read_only=true' T        # 23 tools, no write tools
```

## What the results show

| Version | Started with `--http --read-only` | `--http`, URL `?read_only=true` | `--http`, plain URL (control) | stdio `--read-only` / no flag (controls) |
|---|---|---|---|---|
| 0.22.0 | Starts with no warning; offers all 37 tools, 10 of them write tools | 23 tools, no write tools | 37 tools, 10 write tools | 23 / 37 |
| 0.23.0 | Refuses to start, exit 1: "--read-only is not supported with --http. Set read_only in the URL instead, e.g. /mcp?read_only=true." | 23 tools, no write tools | 37 tools, 10 write tools | 23 / 37 |

The 10 write tools are `apply_migration`, `create_branch`, `create_project`, `delete_branch`, `deploy_edge_function`, `merge_branch`, `pause_project`, `rebase_branch`, `reset_branch` and `restore_project`, the list `list-tools.mjs` checks. Read-only also hides four more tools that change state: `create_notebook`, `delete_notebook`, `submit_feedback` and `delete_feedback`. The 23 tools left are the same on both versions and in every run.

Case 4: on `?read_only=true`, `apply_migration` called by name is not refused as an unknown tool. It reaches the tool, whose own check answers "Cannot apply migration in read-only mode.", and the stand-in API received no request. The same call on the plain URL sent `POST /v1/projects/abcdefghijklmnopqrst/database/migrations` to the stand-in. Only `apply_migration` was called this way.

## Gaps the tester found, and where each is closed

The tester's list is in [comparison.md](supabase-mcp/reproduction-2026-12-24/comparison.md#gaps-in-the-written-steps), unchanged.

1. `RESULTS.md` and `list-tools.mjs` weren't on the private main branch. They are now, and both are copied here.
2. The token wasn't mentioned. See [Set the access token to a fake value](#set-the-access-token-to-a-fake-value).
3. No server command for the URL cases. See [The exact server commands](#the-exact-server-commands).
4. No published 0.22.0 row for the plain-URL control. The reproduction ran it (case 3c): 37 tools, 10 write tools, the same as 0.23.0. This assay's 0.22.0 control is that row.
5. Where `list-tools.mjs` goes. Next to `node_modules`; `rerun.sh` puts it there.
6. No script for the 3 runs. [rerun.sh](rerun.sh) runs them and compares the outputs.
