#!/bin/sh
# Check a reproduction against the committed runs. Exits nonzero when any step fails:
# a file is incomplete, any run's gates fail, or any case's verdict differs or is missing on either side.
# Usage: sh check_repro.sh reruns/<name>/results-run3.jsonl   (from this folder)
set -u
MINE=$1
RC=0
python -I complete.py results-run1.jsonl:1 results-run2.jsonl:2 "$MINE":3 || RC=1
python -I harness.py --status 1 results-run1.jsonl || RC=1
python -I harness.py --status 2 results-run2.jsonl || RC=1
python -I harness.py --status 3 "$MINE" || RC=1
OUT=$(python -I ../../common/compare.py ../../common "$MINE" results-run1.jsonl results-run2.jsonl) || RC=1
printf '%s\n' "$OUT"
LAST=$(printf '%s\n' "$OUT" | tail -1)
case "$LAST" in
  *"Disagree: 0. Only in committed: 0. Only in ours: 0."*) ;;
  *) echo "verdicts differ or cases are missing"; RC=1 ;;
esac
[ "$RC" = 0 ] && echo "reproduction check passed" || echo "reproduction check FAILED"
exit $RC
