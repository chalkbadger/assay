#!/bin/bash
# usage: run.sh <checkout-dir> <label>
set -eu
co=$1; label=$2
stage=$(mktemp -d /tmp/rerun0004-stage-$label-XXXX)
curl -fsSL https://github.com/agentgateway/agentgateway/releases/download/v1.9.0/agentgateway-linux-amd64 -o "$stage/agentgateway"
curl -fsSL https://raw.githubusercontent.com/rahshaun44-byte/deadstop/a958cea9700eb95391d7150c001c4f209fe3e192/demo/issue_tracker_server.py -o "$stage/issue_tracker_server.py"
curl -fsSL https://raw.githubusercontent.com/chalkbadger/assay/7da4e81b9fcd241e912344c5188b919731270169/assays/ASSAY-2026-0001/evidence/harness/raw_tee.py -o "$stage/raw_tee.py"
chmod 700 "$stage/agentgateway"
sha256sum "$stage"/* > /workspace/rerun0004/env-$label.txt
{ echo "assay_checkout=$(git -C "$co" rev-parse HEAD)"; uname -srm; grep PRETTY /etc/os-release; python3 --version; openssl version; "$stage/agentgateway" --version; } >> /workspace/rerun0004/env-$label.txt 2>&1
cd "$co/assays/ASSAY-2026-0004/evidence"
sudo -n unshare -n env AGENTGATEWAY="$stage/agentgateway" TRACKER="$stage/issue_tracker_server.py" TEE="$stage/raw_tee.py" \
  bash -c 'ip link set lo up; echo "interfaces: $(ip -br link | tr "\n" ";")"; exec setpriv --reuid=1000 --regid=1000 --init-groups env HOME=/home/blob bash -c "set -eu; sha256sum -c SHA256SUMS; test ! -e results; start=\$(date +%s.%N); set +e; timeout 600 python3 -m unittest discover -s tests -v; rc=\$?; echo EXIT=\$rc ELAPSED=\$(echo \"\$(date +%s.%N) - \$start\" | bc)"'
