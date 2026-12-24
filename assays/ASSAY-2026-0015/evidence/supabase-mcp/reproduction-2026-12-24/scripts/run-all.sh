#!/usr/bin/env bash
# Runs every case 3 times on one version. Usage: run-all.sh <version-dir> <out-dir>
set -u
V="$1"; OUT="$2"; mkdir -p "$OUT"; cd "$V"
BIN=./node_modules/.bin/mcp-server-supabase
LT="node list-tools.mjs"; CT="node call-tool.mjs"
export SUPABASE_ACCESS_TOKEN=sbp_test_not_a_real_token
T=T
start() { # name, flags...
  local name=$1; shift
  $BIN "$@" >"$OUT/$name.server.log" 2>&1 & PID=$!
  for i in $(seq 1 50); do
    if ! kill -0 $PID 2>/dev/null; then wait $PID; echo "exit=$?" >>"$OUT/$name.server.log"; PID=; return 1; fi
    curl -s -o /dev/null http://localhost:3111/ && return 0; sleep 0.2; done
  return 0
}
stop() { [ -n "${PID:-}" ] && kill $PID 2>/dev/null && wait $PID 2>/dev/null; PID=; sleep 0.3; }
for r in 1 2 3; do
  # Case 1: --http --read-only --http-token T, plain URL
  n=c1-http-readonly-flag-run$r
  echo "\$ $BIN --http --read-only --http-token $T   (env SUPABASE_ACCESS_TOKEN=fake)" >"$OUT/$n.txt"
  if start $n --http --read-only --http-token $T; then
    echo "\$ $LT http http://localhost:3111/mcp $T" >>"$OUT/$n.txt"; $LT http http://localhost:3111/mcp $T >>"$OUT/$n.txt" 2>&1; stop
  else echo "server did not start; log:" >>"$OUT/$n.txt"; cat "$OUT/$n.server.log" >>"$OUT/$n.txt"; fi
  # Case 2: --http, ?read_only=true
  n=c2-http-url-readonly-run$r
  echo "\$ $BIN --http --http-token $T   (env SUPABASE_ACCESS_TOKEN=fake)" >"$OUT/$n.txt"
  start $n --http --http-token $T
  echo "\$ $LT http 'http://localhost:3111/mcp?read_only=true' $T" >>"$OUT/$n.txt"; $LT http 'http://localhost:3111/mcp?read_only=true' $T >>"$OUT/$n.txt" 2>&1
  # Case 4 (run once per version, on run 1): call apply_migration on ?read_only=true
  if [ $r = 1 ]; then
    n4=c4-call-apply-migration
    A='{"project_id":"abcdefghijklmnopqrst","name":"assay_noop","query":"select 1"}'
    echo "\$ $CT 'http://localhost:3111/mcp?read_only=true' $T apply_migration '$A'" >"$OUT/$n4.txt"
    $CT 'http://localhost:3111/mcp?read_only=true' $T apply_migration "$A" >>"$OUT/$n4.txt" 2>&1
    echo "# control: same call on the plain URL (no read_only)" >>"$OUT/$n4.txt"
    echo "\$ $CT 'http://localhost:3111/mcp' $T apply_migration '$A'" >>"$OUT/$n4.txt"
    $CT 'http://localhost:3111/mcp' $T apply_migration "$A" >>"$OUT/$n4.txt" 2>&1
  fi
  # Control: --http plain URL without --read-only (same server)
  n=c3c-http-plain-run$r
  echo "\$ $BIN --http --http-token $T   (env SUPABASE_ACCESS_TOKEN=fake)" >"$OUT/$n.txt"
  echo "\$ $LT http http://localhost:3111/mcp $T" >>"$OUT/$n.txt"; $LT http http://localhost:3111/mcp $T >>"$OUT/$n.txt" 2>&1
  stop
  # Controls: stdio with and without --read-only
  n=c3a-stdio-readonly-run$r; echo "\$ $LT stdio --read-only" >"$OUT/$n.txt"; $LT stdio --read-only >>"$OUT/$n.txt" 2>&1
  n=c3b-stdio-plain-run$r; echo "\$ $LT stdio" >"$OUT/$n.txt"; $LT stdio >>"$OUT/$n.txt" 2>&1
done
