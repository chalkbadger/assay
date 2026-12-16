#!/bin/sh
# Three live runs. Each writes results/run-N.jsonl and results/run-N.xml; compare.py checks that
# every scenario's outcome and what the server received agree across the three.
cd "$(dirname "$0")" || exit 1
mkdir -p results
for n in 1 2 3; do
  ./run.sh -q "$@" > "scratch-live-$n.log" 2>&1
  echo "run $n: $(tail -n 1 "scratch-live-$n.log")"
  cp results.jsonl "results/run-$n.jsonl" && cp results.xml "results/run-$n.xml"
done
exec "$WIRTH_VENV/bin/python" -I harness/compare_runs.py results/run-1.jsonl results/run-2.jsonl results/run-3.jsonl
