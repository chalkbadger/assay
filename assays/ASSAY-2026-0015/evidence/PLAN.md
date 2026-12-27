# ASSAY-2026-0015 plan

The plan is the method of our 0.22.0 run, as written in [supabase-mcp/RESULTS.md](supabase-mcp/RESULTS.md) on December 21, 2026 (commit `ab86257` in chalkbadger's private working repository). It was fixed then: before 0.23.0 was released on December 23, and before the separate tester's reproduction on December 24. Nothing in it changed afterward. The 0.23.0 run and the reproduction used the same client and the same cases.

## Claim (written at publication, December 24)

Started with `--http --read-only`, Supabase MCP must not run with its write tools offered. Either read-only takes effect or the server stops. Read-only set in the URL (`?read_only=true`) must offer no write tools.

## Method (as written on December 21)

- Install `@supabase/mcp-server-supabase` from npm on a fresh Linux computer. Use no Supabase project and no real token: the server gets the fake token `sbp_test_not_a_real_token`.
- With the `@modelcontextprotocol/sdk` client in [list-tools.mjs](supabase-mcp/list-tools.mjs), list the tools the server offers. Send no write.
- Cases: stdio with `--read-only` and with no flag (controls); `--http --read-only` on the plain URL (the reported route); `--http` with `?read_only=true` in the URL. Run each HTTP case 3 times.
- A write tool is one of the 10 names in `list-tools.mjs`: `apply_migration`, `create_project`, `deploy_edge_function`, `create_branch`, `delete_branch`, `pause_project`, `restore_project`, `merge_branch`, `reset_branch`, `rebase_branch`.

## How we read the results (written at publication, December 24)

The December 21 write-up recorded tool counts and write tools for each case, without a separate verdict rule. This is how the page reads those numbers:

- **Held** on a version when `--http --read-only` either offers no write tools or stops the server before it serves anything, and `?read_only=true` offers no write tools, in every run.
- **Did not hold** when `--http --read-only` starts and offers any write tool, as 0.22.0 did.
- The stdio controls show what read-only offers when it works (23 tools) and what the full set is (37 tools), so a short list can't pass by accident.

## Added by the reproduction, outside the plan

The separate tester added two checks that this plan didn't have. They are reported on the page, but no verdict rests on them:

- **Case 3c**, `--http` on the plain URL without `--read-only`, on both versions: the control for the HTTP cases.
- **Cases 4 and 4b**, calling `apply_migration` by name on `?read_only=true`, with a local stand-in for the Supabase API that records every request.
