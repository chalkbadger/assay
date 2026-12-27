#!/bin/bash
# Reruns the #5002 check: stock examples/mcp-authorization config, default logging,
# recording server in front of server-everything. Usage: run-5002.sh <version> <run-number>
set -u; V=$1; R=$2; D=$(cd "$(dirname "$0")" && pwd); OUT=$D/results/$V/run-$R; mkdir -p $OUT $D/.upstream-home
J=$D/src/manifests/jwt
env -i PATH=$(dirname $(which node)):/usr/bin:/bin HOME=$D/.upstream-home npm_config_cache=$HOME/.npm PORT=3002 npx -y @modelcontextprotocol/server-everything@2.5.0 streamableHttp > $OUT/upstream-server.log 2>&1 &
UP=$!; node $D/tee.js 3001 3002 $OUT/recorded.jsonl & TP=$!
for i in $(seq 120); do curl -s -o /dev/null localhost:3002/mcp && break; sleep 0.5; done
(cd $D/src-$V && exec $D/agentgateway-$V -f examples/mcp-authorization/config.yaml) > $OUT/gateway.log 2>&1 & GP=$!
for i in $(seq 30); do curl -s -o /dev/null localhost:3000/mcp && break; sleep 0.5; done
step(){ echo "### $1" >> $OUT/client.txt; shift; $D/call.sh "$@" >> $OUT/client.txt 2>&1; sleep 0.5; }
step "example1 tools/list" $J/example1.key list
step "example2 tools/list" $J/example2.key list
step "example1 get-env" $J/example1.key get-env
step "example2 get-env" $J/example2.key get-env
step "example2 echo" $J/example2.key echo '{"message":"hi"}'
step "example2 no-such-tool" $J/example2.key no-such-tool
step "example1 no-such-tool" $J/example1.key no-such-tool
sleep 1; kill $GP $TP; pkill -P $UP; kill $UP; pkill -f 'mcp-server-everything streamableHttp'; sleep 1
