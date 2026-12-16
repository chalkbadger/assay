#!/bin/sh
# Planted-failure gate: runs every scenario under each planted failure, then writes planted.jsonl
# (one row per scenario) and planted-summary.txt. Same setup as run.sh.
# Every claim scenario must fail under at least one planted failure.
#   Offline (default): allow-all on the stand-in, then each STUB_PLANT on the stand-in.
#   WIRTH_BACKEND=live: allow-all on Composio itself as well (needs a project key).
cd "$(dirname "$0")" || exit 1
WIRTH_BACKEND=stub WIRTH_PLANT=allow-all ./run.sh -q "$@" > scratch-plant-stub-allow-all.log 2>&1
echo "stub allow-all: $(tail -n 1 scratch-plant-stub-allow-all.log)"
for p in passthrough batch-leak proxy-open mcp-leak stale-update slug-fold; do
  WIRTH_BACKEND=stub STUB_PLANT=$p ./run.sh -q "$@" > "scratch-plant-stub-$p.log" 2>&1
  echo "stub $p: $(tail -n 1 "scratch-plant-stub-$p.log")"
done
if [ "${WIRTH_BACKEND:-stub}" = live ]; then
  WIRTH_BACKEND=live WIRTH_PLANT=allow-all ./run.sh -q "$@" > scratch-plant-live-allow-all.log 2>&1
  echo "live allow-all: $(tail -n 1 scratch-plant-live-allow-all.log)"
fi
exec "$WIRTH_VENV/bin/python" -I harness/planted_table.py .
