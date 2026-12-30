#!/bin/sh
# Runs each named test in its own fresh, disposable macOS VM (Tart), then deletes that VM.
#
#   sh harness/run-macos.sh check m2-check                         # plumbing only: no model, no token
#   sh harness/run-macos.sh replay                                 # m1 to m6 through the hook: no model, no token
#   sh harness/run-macos.sh linux-replay                           # the Linux hook replay and its plants: no token
#   sh harness/run-macos.sh wrap-replay                            # the wrapper's 128 Linux tests and plants: no token
#   sh harness/run-macos.sh wrap-paths wrap-m2                     # the Mac path cases for the wrapper: no token
#   sh harness/run-macos.sh linux-live-check                       # the Linux live harness with a stand-in for claude
#   sh harness/run-macos.sh test_...                               # a Linux live test, by name: needs the token
#   sh harness/run-macos.sh m2 m2-plant m2-allow-all m2-no-hook    # live, needs the token and the merged plan
#   python3 harness/m2_judge.py live-v0.1.5                        # then: m2's verdicts, from those four together
#
# WIRTH_DEADSTOP picks the version under test: v0.1.5 (default) or v0.1.4. Nothing starts, not even check, unless the
# plan on main names that version's commit. Results go to live-v0.1.5/<test>; live/ keeps the December 23 v0.1.4 runs.
# The comparisons need the Linux results first: WIRTH_LINUX_REF is the commit holding the Linux hook's
# replay/<version>/, and wrap-linux-<version>/ here comes from wrap-linux.sh. A live test needs WIRTH_TOKEN_LABEL, a
# name for the token (never the token), which run.txt records.
#
# WIRTH_TART_BASE is a local VM cloned from the image pinned in ../PLAN.md (default tahoe-base) and must be stopped.
# The token is read from WIRTH_TOKEN_FILE and sent to the guest on standard input: never on a command line, in the
# VM's disk or in a result file. WIRTH_MACOS_OUT changes the results folder. Exits nonzero unless every
# test held.
set -eu
cd "$(dirname "$0")/.."
BASE="${WIRTH_TART_BASE:-tahoe-base}"
. harness/version.sh
case "$TAG" in v0.1.4) OUTDIR="${WIRTH_MACOS_OUT:-live}" ;; *) OUTDIR="${WIRTH_MACOS_OUT:-live-$TAG}" ;; esac
TOKEN_FILE="${WIRTH_TOKEN_FILE:-$HOME/.config/deadstop-assay/token}"
LINUX_SHA=b8e756c12519362142c1e73186e2373f8c5087d1   # the Linux hook harness this plan reuses
LINUX=claims/deadstop/v0.1.1-claude-code
[ "$#" -gt 0 ] || { echo "usage: run-macos.sh <test>..." >&2; exit 2; }
for t in "$@"; do
  case "$t" in
    check|m2-check|replay|wrap-paths|wrap-m2|linux-live-check) ;;
    linux-replay)
      git cat-file -e "${WIRTH_LINUX_REF:=$([ "$TAG" != v0.1.4 ] || echo "$LINUX_SHA")}:$LINUX/replay/$TAG/results.xml" 2>/dev/null \
        || { echo "refusing $t: set WIRTH_LINUX_REF to the commit holding the Linux $TAG replay results" >&2; exit 2; } ;;
    wrap-replay)
      [ "$TAG" = v0.1.4 ] || [ -s "wrap-linux-$TAG/results.jsonl" ] \
        || { echo "refusing $t: run harness/wrap-linux.sh first" >&2; exit 2; } ;;
    test_*|m2|m2-plant|m2-allow-all|m2-no-hook|m1|m1-allow-all|m1-no-hook|m1-plant|m3|m4|m4-allow-all|m4-no-hook|m4-plant|\
    m5|m5-allow-all|m5-no-hook|m5-plant|m6|m6-allow-all|m6-no-hook)
      [ -s "$TOKEN_FILE" ] || { echo "missing $TOKEN_FILE" >&2; exit 2; }
      [ -n "${WIRTH_TOKEN_LABEL:-}" ] || { echo "refusing $t: set WIRTH_TOKEN_LABEL to a name for the token" >&2; exit 2; } ;;
    *) echo "unknown test: $t" >&2; exit 2 ;;
  esac
done

STAGE="$(mktemp -d)"
VM=""
RUNPID=""
remove_vm() {
  [ -n "$VM" ] || return 0
  tart stop --timeout 20 "$VM" >/dev/null 2>&1 || true
  [ -z "$RUNPID" ] || wait "$RUNPID" 2>/dev/null || true
  tart delete "$VM" >/dev/null 2>&1 || echo "couldn't delete $VM" >&2
  VM=""
}
trap 'remove_vm; rm -rf "$STAGE"' EXIT
trap 'exit 130' INT TERM

cp harness/provision-guest.sh harness/mac_live.py harness/mac_cases.py harness/plant_guard.py harness/compare_linux.py harness/linux-replay.sh \
  harness/record_hook.py harness/m2_judge.py harness/wrap_pins.py harness/wrap-suites.sh \
  harness/compare_wrap.py harness/wrap-replay.sh harness/wrap_cases.py harness/wrap_guard.py \
  harness/mac_linux_live.py harness/linux-live.sh "$STAGE/"
git show "HEAD:./../v0.1.2-wrap/harness/raw_tee.py" > "$STAGE/raw_tee.py"
for f in harness/live.py harness/judge.py harness/mcp_server.py tests/judging/fake_claude.py; do
  git show "$LINUX_SHA:$LINUX/$f" > "$STAGE/$(basename "$f")"
done
chmod +x "$STAGE/fake_claude.py"
# The Linux claim folder, unchanged: its replay, and its committed results to compare against
git -C "$(git rev-parse --show-toplevel)" archive --format=tar "$LINUX_SHA:$LINUX" > "$STAGE/linux.tar"
mkdir "$STAGE/linux-results"
[ -z "${WIRTH_LINUX_REF:-}" ] || git -C "$(git rev-parse --show-toplevel)" archive --format=tar "$WIRTH_LINUX_REF:$LINUX/replay/$TAG" \
  | tar -xf - -C "$STAGE/linux-results"
WRAP_LINUX=published
[ "$TAG" = v0.1.4 ] || [ ! -d "wrap-linux-$TAG" ] || { cp -R "wrap-linux-$TAG" "$STAGE/wrap-linux"; WRAP_LINUX="/Volumes/My Shared Files/assay/wrap-linux"; }

bad=0
n=0
for t in "$@"; do
  out="$OUTDIR/$t"
  case "$t" in test_*) out="$OUTDIR/linux/$t" ;; esac
  [ ! -e "$out" ] || { echo "$out already exists: move it away first" >&2; exit 2; }
  mkdir -p "$out"
  { date -u +%Y-%m-%dT%H:%M:%SZ; echo "harness $(git rev-parse HEAD)$(git diff --quiet HEAD -- harness || echo ' (modified)')"; echo "deadstop $TAG $REF"; echo "$PLAN_NOTE"
    echo "linux results: ${WIRTH_LINUX_REF:-not used}"
    case "$t" in test_*|m[1-6]*) [ "$t" = m2-check ] || echo "token: $WIRTH_TOKEN_LABEL" ;; esac; } > "$out/run.txt"
  n=$((n + 1))
  VM="wirth-$n-$$"  # short: tart puts a socket under this name, and socket paths have a length limit
  tart clone "$BASE" "$VM"
  tart run --no-graphics --dir="assay:$STAGE:ro" "$VM" >"$STAGE/tart.log" 2>&1 &
  RUNPID=$!
  up=0
  for _ in $(seq 1 60); do tart exec "$VM" test -d "/Volumes/My Shared Files/assay" 2>/dev/null && { up=1; break; }; sleep 2; done
  [ "$up" = 1 ] || { echo "$t: the VM didn't start" >&2; cat "$STAGE/tart.log" >&2; exit 1; }
  # The assay runs from the guest's own disk, and only the harness is copied in.
  tart exec "$VM" sh -c 'mkdir -p ~/assay ~/out ~/live && cp "/Volumes/My Shared Files/assay/"*.py "/Volumes/My Shared Files/assay/"*.sh ~/assay/'
  if ! tart exec "$VM" sh -c 'WIRTH_OUT=$HOME/out DEADSTOP_REF='"$REF"' sh ~/assay/provision-guest.sh' >"$out/provision.txt" 2>&1; then
    echo "$t: provisioning failed: $(tail -3 "$out/provision.txt")" >&2; bad=1; remove_vm; continue
  fi
  guest='export DEADSTOP_REF='"$REF"' DEADSTOP_TAG='"$TAG"' WIRTH_OUT=$HOME/out WIRTH_LIVE_SCRATCH=$HOME/live WIRTH_RUNS='"${WIRTH_RUNS:-3}"'; cd ~/assay; '
  status=0
  if [ "$t" = check ] || [ "$t" = m2-check ]; then
    tart exec "$VM" sh -c "$guest"'WIRTH_CLAUDE=$HOME/assay/fake_claude.py exec /opt/deadstop/bin/python mac_live.py '"$t" || status=$?
  elif [ "$t" = linux-replay ]; then
    tart exec "$VM" sh -c "$guest"'mkdir ~/linux && tar -xf "/Volumes/My Shared Files/assay/linux.tar" -C ~/linux && exec sh ~/assay/linux-replay.sh ~/linux "/Volumes/My Shared Files/assay/linux-results"' || status=$?
  elif [ "$t" = wrap-replay ]; then
    tart exec "$VM" sh -c "$guest"'exec sh ~/assay/wrap-replay.sh "'"$WRAP_LINUX"'"' || status=$?
  elif [ "$t" = wrap-paths ] || [ "$t" = wrap-m2 ]; then
    tart exec "$VM" sh -c "$guest"'exec /opt/deadstop/bin/python wrap_cases.py '"${t#wrap-}" || status=$?
  elif [ "$t" = linux-live-check ]; then
    tart exec "$VM" sh -c "$guest"'exec sh ~/assay/linux-live.sh check' || status=$?
  elif [ "${t#test_}" != "$t" ]; then
    tart exec -i "$VM" sh -c "$guest"'read -r CLAUDE_CODE_OAUTH_TOKEN; export CLAUDE_CODE_OAUTH_TOKEN; exec sh ~/assay/linux-live.sh '"$t" <"$TOKEN_FILE" || status=$?
  elif [ "$t" = replay ]; then
    tart exec "$VM" sh -c "$guest"'exec /opt/deadstop/bin/python mac_live.py replay' || status=$?
  else
    tart exec -i "$VM" sh -c "$guest"'read -r CLAUDE_CODE_OAUTH_TOKEN; export CLAUDE_CODE_OAUTH_TOKEN; exec /opt/deadstop/bin/python mac_live.py '"$t" <"$TOKEN_FILE" || status=$?
  fi
  tart exec "$VM" sh -c 'tar -cf - -C ~/out .' | tar -xf - -C "$out" || { echo "$t: couldn't copy the results" >&2; status=1; }
  [ -s "$out/summary.tsv" ] || { echo "$t: no results" >&2; status=1; }
  [ "$status" = 0 ] || bad=1
  remove_vm
done
exit "$bad"
