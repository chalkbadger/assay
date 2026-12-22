#!/usr/bin/env bash
# One complete run on a fresh cluster: setup/cluster.sh, then test 1 (harness.py) and test 2 (harness_routes2.py).
# Usage: PY=/path/to/venv/bin/python [OUT=DIR] setup/run.sh WORKDIR CFGDIR RUN_NUMBER [both|test1|routes2]
# Writes results-test1-run<N>.jsonl and results-routes2-run<N>.jsonl into OUT (default: reruns/run<N>-<UTC time>
# next to the harnesses), then checks that no credential value is left in either file. Never deletes or
# overwrites a results file: it stops if one is already there. Deletes the cluster and containers at the end.
set -euo pipefail
W=$(cd "$1" && pwd); mkdir -p "$2"; CFG=$(cd "$2" && pwd); N=$3; WHICH=${4:-both}
HERE=$(cd "$(dirname "$0")/.." && pwd)
PY=${PY:-python3}
OUT=${OUT:-$HERE/reruns/run$N-$(date -u +%Y%m%dT%H%M%SZ)}
mkdir -p "$OUT"; OUT=$(cd "$OUT" && pwd)
for t in test1 routes2; do
  [ "$WHICH" = both ] || [ "$WHICH" = "$t" ] || continue
  if [ -e "$OUT/results-$t-run$N.jsonl" ]; then
    echo "$OUT/results-$t-run$N.jsonl already exists; choose another OUT or run number" >&2; exit 1
  fi
done
echo "Writing results to $OUT"
export PATH="$W/bin:$PATH" KUBECONFIG="$W/host.kubeconfig"
rm -rf "$CFG-hup"
bash "$HERE/setup/cluster.sh" "$W" "$CFG"
for t in test1 routes2; do
  [ "$WHICH" = both ] || [ "$WHICH" = "$t" ] || continue
  h=harness.py; [ $t = routes2 ] && h=harness_routes2.py
  "$PY" -I "$HERE/$h" "$N" "$OUT/results-$t-run$N.jsonl" "$CFG"
  "$PY" -I "$HERE/redact.py" "$OUT/results-$t-run$N.jsonl"
done
docker rm -f assay-k8s-am assay-k8s-http >/dev/null 2>&1 || true
kind delete cluster --name assay-ro
