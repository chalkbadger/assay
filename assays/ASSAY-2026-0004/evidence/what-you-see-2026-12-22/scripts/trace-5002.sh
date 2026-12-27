#!/bin/bash
# agctl trace of a denied get-env call on v1.8.1, stock config. Usage: trace-5002.sh
cd "$(dirname "$0")"; D=$PWD; OUT=$D/results/trace-1.8.1; mkdir -p $OUT $D/.upstream-home; J=$D/src/manifests/jwt; NB=$(dirname $(which node))
env -i PATH=$NB:/usr/bin:/bin HOME=$D/.upstream-home PORT=3002 npx -y @modelcontextprotocol/server-everything@2.5.0 streamableHttp > $OUT/upstream-server.log 2>&1 &
node $D/tee.js 3001 3002 $OUT/recorded.jsonl & TP=$!
for i in $(seq 120); do curl -s -o /dev/null localhost:3002/mcp && break; sleep 0.5; done
(cd $D/src-1.8.1 && exec $D/agentgateway-1.8.1 -f examples/mcp-authorization/config.yaml) > $OUT/gateway.log 2>&1 & GP=$!
for i in $(seq 30); do curl -s -o /dev/null localhost:3000/mcp && break; sleep 0.5; done
$D/agctl proxy trace --local --raw --follow=20s > $OUT/trace.jsonl 2> $OUT/trace.err & AP=$!
sleep 2
$D/call.sh $J/example2.key get-env > $OUT/client.txt 2>&1
wait $AP; kill $GP $TP; pkill -f 'mcp-server-everything streamableHttp'
