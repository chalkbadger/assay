#!/usr/bin/env bash
# Reruns every case of ASSAY-2026-0016 on Langfuse 4.104.0 (first release with the fix),
# 4.105.0 (latest at the time) and 4.103.0 (before the fix), 3 runs each from an empty database.
#
# Usage, from this folder:   ./rerun.sh [out-dir]       (default: ./rerun-<UTC time>)
#
# Needs Docker with Compose v2, git, python3, openssl, curl and agent-browser (for the web form),
# and free ports 3000, 3031 and 8765. About 15 minutes per release. Writes only to out-dir.
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
OUT="${1:-$HERE/rerun-$(date -u +%Y%m%dT%H%M%SZ)}"
mkdir -p "$OUT"; OUT="$(cd "$OUT" && pwd)"
cp -r "$HERE/scripts/." "$OUT/"
for v in ${RELEASES:-4.104.0 4.105.0 4.103.0}; do
  (cd "$OUT" && LANGFUSE_REF=v$v LANGFUSE_IMAGE_TAG=$v ./run.sh && rm -rf "results-$v" && mv results "results-$v")
  tail -1 "$OUT/results-$v/summary.md"
done
echo "done: compare $OUT/results-*/summary.md with $HERE/results/"
