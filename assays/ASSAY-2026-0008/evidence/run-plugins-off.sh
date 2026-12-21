#!/bin/sh
# PLAN.md change "2026-12-21 (#76)": plugins off in the locked file. Results in results/plugins-off/.
#   sudo -n ./run-plugins-off.sh
# 1. Run 1: every claim scenario, plant, control and scope row once under the updated file.
# 2. Runs 2 and 3: the claim, P1 and read-control rows of M5 and the four other places that turn
#    plugins back on (M5P, M5J, M5C, M5E), and the controls (each judged over 3 runs).
# 3. Every single-run row that differs from #72's three-run verdict (results/) is rerun 3 times,
#    into results/plugins-off/rerun/.
# 4. harness/judge.py --plugins-off writes results/plugins-off/verdicts.{json,md}; then judge.py
#    results refreshes #72's verdicts.md with the M5 section.
# Exits nonzero when any orchestrator run had a can't-tell row or the plugins-off judge is not ok
# (M5 or one of the four places not held, a control failed, or another row changed). The last command is the status check.
cd "$(dirname "$0")" || exit 2
out=results/plugins-off
mkdir -p "$out" || exit 2
ns() { unshare -m --propagation private python3 -I harness/assay.py --setup plugins-off "$@"; }
ns --results "$out" --runs 1
rc1=$?
ns --results "$out" --runs 2 3 --only M5 M5P M5J M5C M5E --groups claim P1 read --controls
rc2=$?
differing=$(python3 -I harness/judge.py --plugins-off "$out" --baseline results --differing)
rc3=0
if [ -n "$differing" ]; then
  echo "rows that differ from #72, rerun 3 times:" $differing
  # shellcheck disable=SC2086
  ns --results "$out/rerun" --runs 1 2 3 --controls --rows $differing
  rc3=$?
fi
python3 -I harness/judge.py --plugins-off "$out" --baseline results
jrc=$?
python3 -I harness/judge.py results >/dev/null
trc=$?
echo "assay.py exits: run 1 $rc1, runs 2-3 $rc2, reruns $rc3; judge.py --plugins-off exit $jrc"
echo "(judge.py results exit $trc: #72's fixed-setup verdicts, where M5 failed with plugins on; not this run)"
[ "$rc1" -eq 0 ] && [ "$rc2" -eq 0 ] && [ "$rc3" -eq 0 ] && [ "$jrc" -eq 0 ]
