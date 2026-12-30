#!/bin/sh
# Host side. Builds the container, then runs harness/capture.sh in a fresh, throwaway container.
# The dedicated token is read from a file and passed by name only, so it never appears on a command line.
set -eu
cd "$(dirname "$0")"
TOKEN_FILE="${WIRTH_TOKEN_FILE:-$HOME/.config/deadstop-assay/token}"
[ -s "$TOKEN_FILE" ] || { echo "missing $TOKEN_FILE (see README: Running the tests)" >&2; exit 1; }
docker build -q -t deadstop-cc-assay:dev harness >/dev/null
mkdir -p capture
CLAUDE_CODE_OAUTH_TOKEN="$(cat "$TOKEN_FILE")" docker run --rm -e CLAUDE_CODE_OAUTH_TOKEN \
  -v "$PWD/harness:/harness:ro" -v "$PWD/capture:/out" deadstop-cc-assay:dev /harness/capture.sh
