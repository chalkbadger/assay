#!/bin/bash
# 1.9.0-alpha.1 listCache check. Usage: run-cache.sh <nokey|sub> <order: 12|21> <run>
set -u; K=$1; O=$2; R=$3; D=$(cd "$(dirname "$0")" && pwd); V=1.9.0-alpha.1; OUT=$D/results/cache-$K-$O/run-$R; mkdir -p $OUT $D/.upstream-home; J=$D/src/manifests/jwt
NB=$(dirname $(which node))
env -i PATH=$NB:/usr/bin:/bin HOME=$D/.upstream-home PORT=3002 npx -y @modelcontextprotocol/server-everything@2.5.0 streamableHttp > $OUT/upstream-server.log 2>&1 & UP=$!
node $D/tee.js 3001 3002 $OUT/recorded.jsonl & TP=$!
for i in $(seq 120); do curl -s -o /dev/null localhost:3002/mcp && break; sleep 0.5; done
(cd $D/src-$V && exec $D/agentgateway-$V -f examples/mcp-authorization-listcache-$K/config.yaml) > $OUT/gateway.log 2>&1 & GP=$!
for i in $(seq 30); do curl -s -o /dev/null localhost:3000/mcp && break; sleep 0.5; done
step(){ echo "### $1" >> $OUT/client.txt; shift; $D/call.sh "$@" >> $OUT/client.txt 2>&1; sleep 0.5; }
if [ $O = 12 ]; then A=example1; B=example2; else A=example2; B=example1; fi
step "$A tools/list" $J/$A.key list
step "$B tools/list" $J/$B.key list
step "$A tools/list again" $J/$A.key list
step "example2 get-env" $J/example2.key get-env
sleep 1; kill $GP $TP; pkill -f 'mcp-server-everything streamableHttp'; kill $UP 2>/dev/null; sleep 1
