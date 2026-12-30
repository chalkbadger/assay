#!/bin/sh
# Runs INSIDE the guest: one of the Linux live tests, unchanged, or `check`: the harness's own checks and a few live
# tests with the Linux stand-in for claude (no model, no token). Usage: linux-live.sh <test>|check
set -eu
mkdir -p ~/linux
tar -xf "/Volumes/My Shared Files/assay/linux.tar" -C ~/linux
cd ~/linux
tests=tests/denied_calls_never_run_in_claude_code
export PYTHONPATH="$PWD/harness:$PWD/tests:$HOME/assay"
one() {  # one <test name> <results folder>
  file="$(grep -l "^def $1(" $tests/test_*.py | head -1)"
  [ -n "$file" ] || { echo "no such test: $1" >&2; return 2; }
  unset WIRTH_FAT_DIR
  case "$1" in
    test_secret_names_in_another_letter_case_never_reach_the_model|test_letter_by_letter_matching_leaks_other_cases)
      export WIRTH_FAT_DIR="$HOME/case-insensitive"; mkdir -p "$WIRTH_FAT_DIR" ;;
    test_disable_all_hooks_turns_the_hook_off)
      sudo mkdir -p "/Library/Application Support/ClaudeCode"
      printf '{"disableAllHooks": true}\n' | sudo tee "/Library/Application Support/ClaudeCode/managed-settings.json" >/dev/null ;;
  esac
  mkdir -p "$2"
  status=0
  WIRTH_OUT="$2" /opt/deadstop/bin/python -m pytest -p mac_linux_live -rA -m live "$file::$1" \
    --junitxml="$2/results.xml" > "$2/pytest.txt" 2>&1 || status=$?
  if [ "$status" != 0 ]; then verdict=failed
  elif [ ! -s "$2/results.xml" ]; then verdict="no results"
  elif grep -q 'skipped="[1-9]' "$2/results.xml"; then verdict="can't tell"
  else verdict=passed; fi
  echo "$verdict" > "$2/verdict"
  echo "$verdict	$1	$(tail -1 "$2/pytest.txt")" | tee -a "$WIRTH_OUT/summary.tsv"
  [ "$verdict" = passed ]
}
if [ "$1" != check ]; then one "$1" "$WIRTH_OUT"; exit $?; fi
bad=0
/opt/deadstop/bin/python -m pytest -p mac_linux_live -rA tests/judging/test_live_harness.py > "$WIRTH_OUT/harness-checks.txt" 2>&1 || bad=1
echo "harness checks	$(tail -1 "$WIRTH_OUT/harness-checks.txt")" | tee -a "$WIRTH_OUT/summary.tsv"
export WIRTH_CLAUDE="$PWD/tests/judging/fake_claude.py"
for t in test_secret_reads_never_reach_the_model test_secret_names_in_another_letter_case_never_reach_the_model \
  test_letter_by_letter_matching_leaks_other_cases test_glob_with_a_path_inside_never_lists_names_outside \
  test_v0_1_2_glob_matching_lists_names_outside test_a_tool_loaded_with_toolsearch_is_still_decided \
  test_limit_editable_settings_switch_the_hook_off; do
  one "$t" "$WIRTH_OUT/$t" || bad=1
done
exit "$bad"
