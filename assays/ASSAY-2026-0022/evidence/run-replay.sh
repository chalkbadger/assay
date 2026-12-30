#!/bin/sh
# Runs the replay tests (every case marked replay) offline in a fresh, throwaway container: no token, no network.
# With WIRTH_PLANT=allow-all or always-allow, runs them against a planted failure instead.
# WIRTH_DEADSTOP picks the version (version.sh). Output goes to replay/<version> (or WIRTH_REPLAY_OUT).
set -eu
cd "$(dirname "$0")"
. ./version.sh
docker build -q -t "$IMAGE" --build-arg DEADSTOP_SHA="$REF" harness >/dev/null
OUTDIR="${WIRTH_REPLAY_OUT:-replay/$TAG}"
mkdir -p "$OUTDIR"
# The container mounts the output folder by its absolute host path. An absolute WIRTH_REPLAY_OUT is used as given;
# a relative one is taken from here, the claim folder (#92).
case "$OUTDIR" in /*) HOSTOUT="$OUTDIR" ;; *) HOSTOUT="$PWD/$OUTDIR" ;; esac
out="results"; [ -n "${WIRTH_PLANT:-}" ] && out="planted-$WIRTH_PLANT"
rm -f "$OUTDIR/$out.jsonl"
# Runs as the host's user, so the output folder is writable on a Linux host too, where a bind mount keeps the host's
# ownership (review W6).
docker run --rm --network none --user "$(id -u):$(id -g)" -e WIRTH_PLANT="${WIRTH_PLANT:-}" -e WIRTH_OUT=/out \
  -v "$PWD:/assay:ro" -v "$HOSTOUT:/out" -w /assay "$IMAGE" \
  /opt/deadstop/bin/python -m pytest -m replay --junitxml="/out/$out.xml" "$@"
