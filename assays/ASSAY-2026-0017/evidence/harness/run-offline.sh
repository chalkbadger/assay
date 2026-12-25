#!/bin/sh
# Run every case in a fresh container with networking off, as an unprivileged user.
# Usage: run-offline.sh STAGE OUTPUT [run.py options]
set -eu
here=$(cd "$(dirname "$0")" && pwd)
stage=$(cd "${1:?usage: run-offline.sh STAGE OUTPUT [options]}" && pwd)
output=${2:?usage: run-offline.sh STAGE OUTPUT [options]}
shift 2
image=python:3.12-slim@sha256:df5f432ededef71dda688441d1e57f631b2427541ac6cce5cf65da41745d3f76
if [ -n "$(git -C "$here" status --porcelain -- .)" ]; then
  echo "the harness has uncommitted changes; commit them first" >&2
  exit 2
fi
mkdir "$output"   # fails when it exists, so no run overwrites another
chmod 777 "$output"
output=$(cd "$output" && pwd)
exec docker run --rm --init --network none --user 65534:65534 --cap-drop ALL \
  --security-opt no-new-privileges --platform "linux/$(cat "$stage/arch")" \
  --tmpfs /tmp:rw,size=2g,mode=1777 \
  -v "$here:/harness:ro" -v "$stage:/stage:ro" -v "$output:/output" \
  -e BIFROST=/stage/bifrost-http -e TRACKER=/stage/issue_tracker_server.py -e TEE=/stage/raw_tee.py \
  -e ASSAY_COMMIT="$(git -C "$here" rev-parse HEAD)" -e PYTHONDONTWRITEBYTECODE=1 \
  "$image" python3 /harness/run.py /output "$@"
