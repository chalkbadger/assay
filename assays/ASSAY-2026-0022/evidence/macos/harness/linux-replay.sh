#!/bin/sh
# Runs INSIDE the guest: the Linux hook replay, unchanged, then its two planted failures and the comparison.
# Usage: linux-replay.sh <folder holding the Linux claim files> <folder of Linux results>. Results go to $WIRTH_OUT.
set -u
cd "$1" || exit 2
py=/opt/deadstop/bin/python
bad=0
run() {  # run <plant or ""> <results name> <expected pytest exit>
  WIRTH_PLANT="$1" "$py" -m pytest -q -p no:cacheprovider -m replay --junitxml="$WIRTH_OUT/$2.xml" \
    > "$WIRTH_OUT/$2.txt" 2>&1
  code=$?
  echo "$2: pytest exit $code (expected $3): $(grep -E '[0-9]+ (passed|failed)' "$WIRTH_OUT/$2.txt" | tail -1)" \
    | tee -a "$WIRTH_OUT/summary.tsv"
  [ "$code" = "$3" ] || bad=1
}
run "" results 0
run always-allow planted-always-allow 1
run allow-all planted-allow-all 1
"$py" harness/check_plants.py "$WIRTH_OUT" > "$WIRTH_OUT/plants.txt" 2>&1 || bad=1
"$py" "$HOME/assay/compare_linux.py" "$2" "$WIRTH_OUT" > "$WIRTH_OUT/compare-linux.txt" 2>&1 || bad=1
cat "$WIRTH_OUT/plants.txt" "$WIRTH_OUT/compare-linux.txt" | tee -a "$WIRTH_OUT/summary.tsv"
exit "$bad"
