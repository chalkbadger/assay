#!/bin/sh
# Runs the wrapper's 128 tests and planted failures on Linux, in a fresh container with no network: no model, no token.
# The macOS wrap-replay is compared with these results. Usage: sh harness/wrap-linux.sh
# WIRTH_DEADSTOP picks the version, as in run-macos.sh. Results go to wrap-linux-<version>/ (or WIRTH_WRAP_OUT).
set -eu
cd "$(dirname "$0")/.."
. harness/version.sh
OUT="${WIRTH_WRAP_OUT:-wrap-linux-$TAG}"
BASE=python:3.12-slim@sha256:df5f432ededef71dda688441d1e57f631b2427541ac6cce5cf65da41745d3f76
ASSAY_REF=5af2b62685b3df35f6ce353aa4116a49d284452b
IMAGE="deadstop-wrap-assay:$TAG"
[ ! -e "$OUT" ] || { echo "$OUT already exists: move it away first" >&2; exit 2; }
docker build -q -t "$IMAGE" -f harness/wrap-linux.Dockerfile --build-arg BASE="$BASE" --build-arg ASSAY_REF="$ASSAY_REF" \
  --build-arg DEADSTOP_REF="$REF" harness >/dev/null
mkdir -p "$OUT"
{ date -u +%Y-%m-%dT%H:%M:%SZ; echo "harness $(git rev-parse HEAD)$([ -z "$(git status --porcelain -- harness)" ] || echo ' (modified)')"
  echo "deadstop $TAG $REF"; echo "assay $ASSAY_REF"; echo "base $BASE"; echo "$PLAN_NOTE"; } > "$OUT/run.txt"
NAME="wirth-wrap-$$"
trap 'docker rm -f "$NAME" >/dev/null 2>&1 || true' EXIT
status=0
docker run --name "$NAME" --network none -e DEADSTOP_REF="$REF" -e DEADSTOP_TAG="$TAG" "$IMAGE" sh -c \
  'mkdir out && export WIRTH_OUT="$PWD/out" && uname -srm > out/wrap-versions.txt && venv/bin/pip freeze 2>/dev/null | grep -i pytest >> out/wrap-versions.txt
   exec sh harness/wrap-suites.sh linux published recorded' || status=$?
docker cp "$NAME:/home/tester/out/." "$OUT/" || status=1
[ -s "$OUT/summary.tsv" ] || { echo "no results" >&2; status=1; }
exit "$status"
