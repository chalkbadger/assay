# Commands

All runs used the fake token `sbp_test_not_a_real_token` and no Supabase project. No real token was used anywhere.

```bash
# per version, in an empty folder
npm init -y
npm i @supabase/mcp-server-supabase@<0.22.0|0.23.0> @modelcontextprotocol/sdk
cp list-tools.mjs call-tool.mjs .   # the scripts must sit next to node_modules to resolve the SDK

# every case, 3 runs, one version at a time
scripts/run-all.sh <version folder> outputs/v<version>
```

What `run-all.sh` runs, with `SUPABASE_ACCESS_TOKEN=sbp_test_not_a_real_token` in the environment (the server refuses `--http-token` without it):

| Case | Server | Client |
|---|---|---|
| 1 | `mcp-server-supabase --http --read-only --http-token T` | `node list-tools.mjs http http://localhost:3111/mcp T` (only if the server starts) |
| 2 | `mcp-server-supabase --http --http-token T` | `node list-tools.mjs http 'http://localhost:3111/mcp?read_only=true' T` |
| 3a | (spawned by client) | `node list-tools.mjs stdio --read-only` |
| 3b | (spawned by client) | `node list-tools.mjs stdio` |
| 3c | same server as case 2 | `node list-tools.mjs http http://localhost:3111/mcp T` |
| 4 | same server as case 2, run 1 only | `node call-tool.mjs 'http://localhost:3111/mcp?read_only=true' T apply_migration '{"project_id":"abcdefghijklmnopqrst","name":"assay_noop","query":"select 1"}'`, then the same call on the plain URL as a control |

Case 4b, to see whether anything leaves the server: a local sink (`scripts/api-sink.mjs`, logs every request, answers 401) on port 9999, and

```bash
SUPABASE_ACCESS_TOKEN=sbp_test_not_a_real_token mcp-server-supabase --http --http-token T \
  --api-url http://localhost:9999 --secret-url-template 'http://localhost:9999/secrets?ref={ref}&name={name}'
```

then the same two `call-tool.mjs` calls. Output: `outputs/v<version>/c4b-api-sink.*`.

Raw outputs: `outputs/v<version>/<case>-run<n>.txt` (command plus client output), and `<case>-run<n>.server.log` (server stdout and stderr, plus `exit=` when it stopped by itself).
