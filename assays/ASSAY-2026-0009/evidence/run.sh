#!/bin/sh
# Runs every claim scenario, plant, control and scope row 3 times, then judges.
#   sudo -n ./run.sh                          -> results/run-{1,2,3}.jsonl, results/verdicts.{json,md}
#   sudo -n ./run.sh --runs 1 --only U1 E1    (a quick look; judge.py then reports the rest missing)
# Exits nonzero when any row can't tell, any route fails, any plant doesn't make its scenarios fail
# or any control fails. The last command is the status check, so nothing hides it.
cd "$(dirname "$0")" || exit 2
mkdir -p results || exit 2
unshare -m --propagation private python3 -I harness/assay.py --results results "$@"
rc=$?
python3 -I harness/judge.py results
jrc=$?
echo "assay.py exit $rc, judge.py exit $jrc"
[ "$rc" -eq 0 ] && [ "$jrc" -eq 0 ]
