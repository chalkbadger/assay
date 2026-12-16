#!/bin/sh
# Planted-failure gate: runs every scenario under each planted failure, then writes planted.jsonl
# (one row per scenario) and planted-summary.txt. Same setup and environment as run.sh.
# Every claim scenario must fail under at least one planted failure.
cd "$(dirname "$0")" || exit 1
for mode in passthrough lenient-decode allow-all; do
  WIRTH_PLANT=$mode ./run.sh -q "$@" > "scratch-plant-$mode.log" 2>&1
  rc=$?
  echo "$mode: $(tail -n 1 "scratch-plant-$mode.log")"
  if [ "$rc" -ne 1 ]; then
    echo "$mode: expected pytest exit 1 for planted failures, got $rc" >&2
    exit 1
  fi
done
exec "$WIRTH_VENV/bin/python" -I harness/planted_table.py .
