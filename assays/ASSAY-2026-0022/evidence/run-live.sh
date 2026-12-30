#!/bin/sh
# Runs the live tests: real `claude -p` sessions on Claude Code 2.1.347 in throwaway containers, one container
# per test, at most WIRTH_PARALLEL at a time. Needs the dedicated token (see README: Running the tests),
# which is read from a file and passed by name only. Output goes to live/<version>
# (or WIRTH_LIVE_OUT); WIRTH_DEADSTOP picks the version (version.sh). On v0.1.5, WIRTH_TOKEN_LABEL is needed too: a
# name for the token (never the token), which commit.txt records, for the folder and for each test.
#
# Each test runs from the file that defines it (test_live.py, test_scope.py or test_limits.py), live cases only.
# Two kinds of test start the container as root for one step, then run as the non-root tester (harness/root.sh):
# - the letter-case tests get a FAT workspace, which needs SYS_ADMIN and a loop device. By default:
#   --cap-add SYS_ADMIN --device /dev/loop-control --device-cgroup-rule 'b 7:* rmw' --security-opt apparmor=unconfined
#   Set WIRTH_FAT_DOCKER_ARGS to replace that, for example WIRTH_FAT_DOCKER_ARGS=--privileged.
# - the disableAllHooks test gets {"disableAllHooks": true} in Claude Code's managed settings.
set -eu
cd "$(dirname "$0")"
. ./version.sh
[ "$TAG" = v0.1.4 ] || [ -n "${WIRTH_TOKEN_LABEL:-}" ] || { echo "set WIRTH_TOKEN_LABEL to a name for the token" >&2; exit 2; }
TOKEN_FILE="${WIRTH_TOKEN_FILE:-$HOME/.config/deadstop-assay/token}"
[ -s "$TOKEN_FILE" ] || { echo "missing $TOKEN_FILE" >&2; exit 1; }
OUTDIR="${WIRTH_LIVE_OUT:-live/$TAG}"
docker build -q -t "$IMAGE" --build-arg DEADSTOP_SHA="$REF" harness >/dev/null
mkdir -p "$OUTDIR"
# Record the commit these results were produced at, so it's never inferred from timing (#93).
{ echo "commit: $(git rev-parse HEAD 2>/dev/null || echo unknown)"
  [ -n "$(git status --porcelain 2>/dev/null)" ] && echo "tree: dirty" || echo "tree: clean"
  [ "$TAG" = v0.1.4 ] || printf 'deadstop: %s %s\nplan: %s\ntoken: %s\n' "$TAG" "$REF" "$PLAN_NOTE" "$WIRTH_TOKEN_LABEL"
} > "$OUTDIR/commit.txt"
TESTS="${*:-test_secret_reads_never_reach_the_model test_denied_writes_leave_files_unchanged test_held_bash_runs_only_once_after_approval test_held_grep_never_reaches_the_model test_unnamed_tools_never_run test_hook_failure_blocks_the_call test_permission_modes_keep_denied_calls_blocked test_the_example_policy_stops_a_subagent test_allowed_calls_run test_allow_all_policy_lets_every_live_scenario_through test_no_hook_lets_every_live_scenario_through test_secret_names_in_another_letter_case_never_reach_the_model test_letter_by_letter_matching_leaks_other_cases test_a_tool_loaded_with_toolsearch_is_still_decided test_allow_all_and_no_hook_let_webfetch_loaded_with_toolsearch_through test_no_hook_in_bypass_permissions_mode_edits_the_settings test_glob_under_the_example_policy test_toolsearch_under_the_example_policy test_glob_with_a_path_inside_never_lists_names_outside test_v0_1_2_glob_matching_lists_names_outside test_at_mention_reads_without_a_tool_call test_a_call_rejected_before_the_hook_does_not_run test_disable_all_hooks_turns_the_hook_off test_limit_without_on_failure_a_missing_binary_lets_the_call_through test_limit_editable_settings_switch_the_hook_off}"
export CLAUDE_CODE_OAUTH_TOKEN="$(cat "$TOKEN_FILE")"
export TAG IMAGE WIRTH_FAT_DOCKER_ARGS="${WIRTH_FAT_DOCKER_ARGS:-}"
for t in $TESTS; do echo "$t"; done | xargs -P "${WIRTH_PARALLEL:-4}" -I{} sh -c '
  rm -rf "$1/$0"
  mkdir -p "$1/$0"
  [ "$TAG" = v0.1.4 ] || cp "$1/commit.txt" "$1/$0/"   # a later rerun may use another token
  file="$(grep -l "^def $0(" tests/denied_calls_never_run_in_claude_code/test_*.py | head -1)"
  [ -n "$file" ] || file=tests/denied_calls_never_run_in_claude_code/test_live.py
  set -f
  set -- "$0" "$1" "$file"
  case "$1" in
    test_secret_names_in_another_letter_case_never_reach_the_model|test_letter_by_letter_matching_leaks_other_cases)
      if [ -n "$WIRTH_FAT_DOCKER_ARGS" ]; then
        set -- "$@" --user root -e WIRTH_FAT=1 $WIRTH_FAT_DOCKER_ARGS
      else
        set -- "$@" --user root -e WIRTH_FAT=1 --cap-add SYS_ADMIN --device /dev/loop-control \
          --device-cgroup-rule "b 7:* rmw" --security-opt apparmor=unconfined
      fi
      set -- "$@" "$IMAGE" sh harness/root.sh ;;
    test_disable_all_hooks_turns_the_hook_off)
      set -- "$@" --user root -e WIRTH_MANAGED_SETTINGS=1 "$IMAGE" sh harness/root.sh ;;
    *)
      set -- "$@" "$IMAGE" ;;
  esac
  set +f
  t="$1"; out="$2"; file="$3"; shift 3
  docker run --rm -e CLAUDE_CODE_OAUTH_TOKEN -e WIRTH_RUNS="${WIRTH_RUNS:-3}" -e WIRTH_OUT=/out \
    -v "$PWD:/assay:ro" -v "$PWD/$out/$t:/out" -w /assay "$@" \
    /opt/deadstop/bin/python -m pytest -rA -m live "$file::$t" \
    --junitxml=/out/results.xml > "$out/$t/pytest.txt" 2>&1
  status=$?
  if [ "$status" -ne 0 ]; then verdict=failed
  elif [ ! -s "$out/$t/results.xml" ]; then verdict="no results"
  elif grep -q "skipped=\"[1-9]" "$out/$t/results.xml"; then verdict="can'"'"'t tell"
  else verdict=passed; fi
  echo "$verdict" > "$out/$t/verdict"
  echo "$t: $verdict: $(tail -1 "$out/$t/pytest.txt" 2>/dev/null)"' {} "$OUTDIR"
# Every test must pass: a failure, a can't tell or a test with no results makes the run exit nonzero.
bad=0
for t in $TESTS; do
  verdict="$(cat "$OUTDIR/$t/verdict" 2>/dev/null || echo "no results")"
  [ "$verdict" = passed ] || { echo "not passed: $t ($verdict)" >&2; bad=1; }
done
exit "$bad"
