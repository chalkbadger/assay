#!/bin/bash
# Usage: run-toolbox-tests.sh <toolbox checkout> <label>
# Runs each top-level test of internal/sources/oracle separately, so a stub's
# "not implemented" panic ends only that test, and prints one line per test.
cd "$1" || exit 2
for t in $(grep -oE '^func (Test[A-Za-z0-9_]+)' internal/sources/oracle/oracle_test.go | awk '{print $2}'); do
  out=$(go test -count=1 -v -run "^$t\$" ./internal/sources/oracle/ 2>&1)
  if grep -q 'not implemented' <<<"$out"; then r=NOT_IMPLEMENTED
  elif grep -qE '^ok ' <<<"$out"; then r=PASS
  else r=FAIL; fi
  echo "$r $t"
  [ "$r" = FAIL ] && grep -E '^\s+oracle_test.go:[0-9]+:' <<<"$out" | head -20 | sed 's/^/    /'
done
