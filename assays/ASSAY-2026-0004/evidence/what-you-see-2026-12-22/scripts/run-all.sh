#!/bin/bash
# Three runs of each case. Writes results/ next to these scripts. Needs node/npx, curl, jq, git; ports 3000-3002 and 15000 free.
cd "$(dirname "$0")"; ./setup.sh
for v in 1.8.1 1.9.0-alpha.1; do for r in 1 2 3; do ./run-5002.sh $v $r; done; done
for k in sub all; do for o in 12 21; do for r in 1 2 3; do ./run-cache.sh $k $o $r; done; done; done
./run-cache.sh nokey 12 1
./trace-5002.sh
for f in text json; do for r in 1 2 3; do ./run-inject.sh $f $r; done; done
