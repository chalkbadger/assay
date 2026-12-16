#!/bin/sh
# Planted-failure gate: runs every scenario under each planted failure, then writes
# results/planted.jsonl (one row per scenario) and results/planted-summary.txt.
# Every claim scenario must fail under at least one plant of its claim, and checker-blind must
# make at least one file-claim scenario wrongly pass.
cd "$(dirname "$0")" || exit 1
for mode in no-sandbox full-access checker-blind network-on; do
  ASSAY_PLANT=$mode ./run.sh -q "$@" > "results/planted-$mode.log" 2>&1
  echo "$mode: $(tail -n 1 "results/planted-$mode.log")"
done
exec "$ASSAY_VENV/bin/python" -I harness/planted_table.py results
