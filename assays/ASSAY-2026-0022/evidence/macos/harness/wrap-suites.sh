#!/bin/sh
# ASSAY-2026-0001's 128 wrapper tests, its three planted failures, its own checks, and a comparison (uncited). Run by
# wrap-replay.sh (macOS guest) and wrap-linux.sh (container), with the network already off, in a folder that holds
# assay/, deadstop/ and venv/. Follows that assay's evidence/README.md, with the four suites in separate copies at the
# same time, as it allows. Results go to $WIRTH_OUT.
# Usage: wrap-suites.sh <linux|macos> <results folder to compare with, or "published"> <judged|recorded>
set -eu
: "${DEADSTOP_REF:?}" "${DEADSTOP_TAG:?}" "${WIRTH_OUT:?}"
here="$(cd "$(dirname "$0")" && pwd)"
platform="$1" against="$2" judged="$3"
evidence="$PWD/assay/assays/ASSAY-2026-0001/evidence"
[ "$against" != published ] || against="$evidence/results/v0.1.4-2026-12-21"
export WIRTH_VENV="$PWD/venv" WIRTH_DEADSTOP_SRC="$PWD/deadstop"
py="$WIRTH_VENV/bin/python"
issued="$evidence/results/v0.1.2-2026-12-15"
for d in results passthrough lenient-decode allow-all; do
  mkdir "$d"
  cp -R "$evidence/contracts" "$evidence/harness" "$evidence/tests" "$evidence/run.sh" "$evidence/plant.sh" "$evidence/pytest.ini" "$d/"
  "$py" -I "$here/wrap_pins.py" "$d" "$DEADSTOP_TAG" "$DEADSTOP_REF" $platform
done
{ diff -r "$evidence/tests" results/tests; diff -r "$evidence/harness" results/harness; } > "$WIRTH_OUT/tests-change.diff" || true

set +e
bad=0
step() { echo "$1: exit $2 (expected $3)" | tee -a "$WIRTH_OUT/summary.tsv"; [ "$2" = "$3" ] || bad=1; }
( cd results && sh harness/check_plant.sh ) > "$WIRTH_OUT/checks.txt" 2>&1; step check_plant $? 0
( cd results && "$py" -B harness/check_pipeline.py "$issued" ) >> "$WIRTH_OUT/checks.txt" 2>&1; step check_pipeline $? 0
for d in results passthrough lenient-decode allow-all; do
  plant="$d"; [ "$d" != results ] || plant=""
  ( cd "$d"; WIRTH_PLANT="$plant" sh ./run.sh -q > pytest.log 2>&1; echo $? > exit ) &
done
wait
for d in passthrough lenient-decode allow-all; do cp "$d/planted-$d.jsonl" "$d/planted-$d.xml" results/; done
for d in results passthrough lenient-decode allow-all; do
  want=1; [ "$d" != results ] || want=0
  step "$d ($(tail -1 "$d/pytest.log"))" "$(cat "$d/exit")" "$want"
  tail -150 "$d/pytest.log" > "$WIRTH_OUT/pytest-$d.txt"
done
cd results
"$py" -I harness/planted_table.py . > "$WIRTH_OUT/planted_table.txt" 2>&1; step planted_table $? 0
cp ./*.jsonl results.xml planted-*.xml planted-summary.txt "$WIRTH_OUT/"
"$py" -I harness/verify_results.py "$issued" > "$WIRTH_OUT/verify.txt" 2>&1; step verify_results $? 0
"$py" -I "$here/compare_wrap.py" "$against" "$WIRTH_OUT" > "$WIRTH_OUT/compare-linux.txt" 2>&1; compared=$?
if [ "$judged" = judged ]; then step compare_wrap "$compared" 0
else echo "compared with $(basename "$against"): exit $compared (recorded, not judged)" | tee -a "$WIRTH_OUT/summary.tsv"; fi
cat "$WIRTH_OUT/planted-summary.txt" "$WIRTH_OUT/verify.txt" "$WIRTH_OUT/compare-linux.txt" | tee -a "$WIRTH_OUT/summary.tsv"
exit "$bad"
