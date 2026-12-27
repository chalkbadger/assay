#!/usr/bin/env bash
# Reruns every case of ASSAY-2026-0015 on Supabase MCP 0.22.0 and 0.23.0, 3 runs each.
#
# Usage, from this folder:   ./rerun.sh [out-dir]       (default: ./rerun-<UTC time>)
#
# Needs Node 22 or later, npm, curl and a free port 3111 (the server's default) and 9999.
# Uses no Supabase project and no real token: SUPABASE_ACCESS_TOKEN is set to the fake value
# sbp_test_not_a_real_token, which the server needs to start with --http-token.
# Installs each version from the reproduction's lockfile with `npm ci`, so the same
# package hashes are used. Writes only to out-dir; the published results are never touched.
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
R="$HERE/supabase-mcp/reproduction-2026-12-24"
OUT="${1:-$HERE/rerun-$(date -u +%Y%m%dT%H%M%SZ)}"
mkdir -p "$OUT"; OUT="$(cd "$OUT" && pwd)"
export SUPABASE_ACCESS_TOKEN=sbp_test_not_a_real_token
A='{"project_id":"abcdefghijklmnopqrst","name":"assay_noop","query":"select 1"}'

for v in 0.22.0 0.23.0; do
  W="$OUT/work/v$v"; mkdir -p "$W"
  cp "$R/setup/v$v/package.json" "$R/setup/v$v/package-lock.json" "$W/"
  (cd "$W" && npm ci --no-audit --no-fund --loglevel=error)
  # The scripts import the SDK by bare name and spawn ./node_modules/.bin/mcp-server-supabase,
  # so they must sit next to node_modules.
  cp "$R/scripts/list-tools.mjs" "$R/scripts/call-tool.mjs" "$W/"
  node -p "require('$W/node_modules/@supabase/mcp-server-supabase/package.json').version" > "$OUT/version-v$v.txt"

  # Cases 1, 2, 3a, 3b, 3c (3 runs each) and case 4 (once), exactly as the reproduction ran them.
  bash "$R/scripts/run-all.sh" "$W" "$OUT/outputs/v$v"

  # Case 4b: does a read-only call to apply_migration send anything to the Supabase API?
  # A local sink on port 9999 stands in for the API, logs every request and answers 401.
  O="$OUT/outputs/v$v"
  node "$R/scripts/api-sink.mjs" > "$O/c4b-api-sink.requests.log" 2>&1 & SINK=$!
  (cd "$W" && ./node_modules/.bin/mcp-server-supabase --http --http-token T \
     --api-url http://localhost:9999 \
     --secret-url-template 'http://localhost:9999/secrets?ref={ref}&name={name}') > "$O/c4b-api-sink.server.log" 2>&1 & SRV=$!
  for i in $(seq 1 50); do curl -s -o /dev/null http://localhost:3111/ && break; sleep 0.2; done
  {
    echo "# server: SUPABASE_ACCESS_TOKEN=sbp_test_not_a_real_token mcp-server-supabase --http --http-token T --api-url http://localhost:9999 --secret-url-template 'http://localhost:9999/secrets?ref={ref}&name={name}'  (local sink logs every request, answers 401)"
    echo "\$ node call-tool.mjs 'http://localhost:3111/mcp?read_only=true' T apply_migration '$A'"
    (cd "$W" && node call-tool.mjs 'http://localhost:3111/mcp?read_only=true' T apply_migration "$A") 2>&1
    echo "# requests seen by the sink so far:"; cat "$O/c4b-api-sink.requests.log"
    echo "\$ node call-tool.mjs 'http://localhost:3111/mcp' T apply_migration '$A'"
    (cd "$W" && node call-tool.mjs 'http://localhost:3111/mcp' T apply_migration "$A") 2>&1
    echo "# requests seen by the sink so far:"; cat "$O/c4b-api-sink.requests.log"
  } > "$O/c4b-api-sink.txt"
  kill $SRV $SINK 2>/dev/null || true; wait $SRV $SINK 2>/dev/null || true; sleep 0.3
done

# Compare each client output with the published one. Server logs carry timestamps, so
# only the .txt files (command plus client output) and the sink's request log are compared.
status=0
for v in 0.22.0 0.23.0; do
  for f in "$R/outputs/v$v"/*.txt "$R/outputs/v$v"/c4b-api-sink.requests.log; do
    n="$(basename "$f")"
    if cmp -s "$f" "$OUT/outputs/v$v/$n"; then echo "same      v$v/$n"; else echo "DIFFERENT v$v/$n"; status=1; fi
  done
done
echo "Outputs in $OUT/outputs. $( [ $status = 0 ] && echo 'Every output matched the published one.' || echo 'Some outputs differ; see above.')"
exit $status
