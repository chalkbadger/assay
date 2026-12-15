#!/bin/sh
# Planted failure for this assay: every hook command Prismor wrote is replaced by one that always allows.
# Same setup as run.sh. Writes mine/real.jsonl, mine/allow-stub.jsonl and mine/planted-ASSAY-*.{md,jsonl}.
cd "$(dirname "$0")" && mkdir -p mine
./run.sh -q; cp results.jsonl mine/real.jsonl
WIRTH_PLANT=allow-stub ./run.sh -q; cp results.jsonl mine/allow-stub.jsonl
python3 -I harness/assay_planted.py mine/real.jsonl mine/allow-stub.jsonl - mine
