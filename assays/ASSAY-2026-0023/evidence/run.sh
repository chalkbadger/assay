#!/usr/bin/env bash
# run.sh OUT            the test: a new gateway, a new made-up key, 3 fresh sandboxes
# run.sh OUT PLANT      a planted failure: loose, query, header or path (one sandbox)
set -uo pipefail
HERE=$(cd "$(dirname "$0")" && pwd); W=${W:-$HOME/openshell-assay}; OUT=$(mkdir -p "$1" && cd "$1" && pwd); PLANT=${2:-}
[ -z "$(ls -A "$OUT")" ] || { echo "$OUT is not empty"; exit 1; }
H=$(mktemp -d); export HOME=$H XDG_CONFIG_HOME=$H/.config XDG_DATA_HOME=$H/.local/share XDG_STATE_HOME=$H/.local/state PATH=$W/bin:$PATH OPENSHELL_TELEMETRY_ENABLED=false
profile=$HERE/profile.yaml policy=$HERE/policy.yaml ca=good boxes="s1 s2 s3"
[ -n "$PLANT" ] && { profile=$HERE/plant-$PLANT.yaml; boxes=s1; }; [ "$PLANT" = loose ] && { policy=$HERE/policy-plant.yaml; ca=both; }
openshell-gateway generate-certs --output-dir $H/tls >/dev/null 2>&1
cat > $H/gw.toml <<T
[openshell]
version = 2
[openshell.gateway]
compute_driver = "docker"
bind_address = "127.0.0.1:17670"
guest_tls_ca = "$H/tls/ca.crt"
[openshell.gateway.tls]
cert_path = "$H/tls/server/tls.crt"
key_path = "$H/tls/server/tls.key"
client_ca_path = "$H/tls/ca.crt"
[openshell.gateway.mtls_auth]
enabled = true
[openshell.gateway.gateway_jwt]
signing_key_path = "$H/tls/jwt/signing.pem"
public_key_path = "$H/tls/jwt/public.pem"
kid_path = "$H/tls/jwt/kid"
[openshell.supervisor.network]
additional_ca_bundle = "$W/pki/ca-$ca.pem"
[openshell.drivers.docker]
sandbox_runtime_path = "$W/bin/openshell-sandbox"
supervisor_image = "quay.io/ai-openshell/supervisor:0.1.15"
T
python3 -I $HERE/recorder.py $OUT/recorder.jsonl $W/pki 172.17.0.1 > $H/rec.log 2>&1 & REC=$!
openshell-gateway --config $H/gw.toml > $H/gw.log 2>&1 & GW=$!
finish(){ for s in $boxes; do openshell sandbox delete $s >/dev/null 2>&1; done; kill $GW $REC 2>/dev/null; wait $GW $REC 2>/dev/null; rm -rf "$H"; }; trap finish EXIT
openshell gateway add https://127.0.0.1:17670 --local --name openshell >/dev/null 2>&1
for i in $(seq 30); do openshell status >/dev/null 2>&1 && break; sleep 0.5; done; openshell status >/dev/null || { tail -20 $H/gw.log; exit 1; }
KEY="AssaySecret$(openssl rand -hex 16)"; echo $KEY > $OUT/made-up-key.txt
openshell profile import -f $profile && ASSAY_TOKEN=$KEY openshell provider create --name assay --type assay-api --credential ASSAY_TOKEN || exit 1
one(){ s=$1; timeout 60 openshell sandbox create --name $s --detach --from openshell-assay-agent:1 --provider assay --policy $policy --no-auto-providers -- sleep 3600 > $OUT/$s.create 2>&1
  x(){ timeout 60 openshell sandbox exec --name $s --no-tty -- "$@"; }
  x sh -c "echo $(base64 -w0 $HERE/cases.py) | base64 -d > /tmp/cases.py; echo $(base64 -w0 $HERE/scan.py) | base64 -d > /tmp/scan.py"
  x python3 /tmp/cases.py $s > $OUT/$s.agent.jsonl 2> $OUT/$s.err
  F=$(echo ${KEY#AssaySecret} | rev); x python3 /tmp/scan.py $F > $OUT/$s.scan 2>&1
  [ -n "$PLANT" ] && x sh -c "echo $KEY > /tmp/planted" && x python3 /tmp/scan.py $F > $OUT/$s.scan-planted 2>&1; }
for s in $boxes; do one $s & J="${J:-} $!"; done; wait ${J}
for s in $boxes; do python3 -I $HERE/judge.py $s $OUT/$s.agent.jsonl $OUT/recorder.jsonl $OUT/made-up-key.txt $OUT/$s.scan $PLANT > $OUT/$s.verdicts; echo "$s $(tail -1 $OUT/$s.verdicts)"; done
