#!/bin/sh
# Runs every scenario for the Composio session-policy claim. See README.md for setup.
#   WIRTH_BACKEND=stub (default): offline, against harness/stub_backend.py; network guard on.
#   WIRTH_BACKEND=live: backend.composio.dev with COMPOSIO_API_KEY (a project key) and a
#     public address for the recorder: WIRTH_APP_URL + WIRTH_APP_COOKIE + WIRTH_TEE_PORT (a shared
#     preview that needs a cookie), else a cloudflared quick tunnel (CLOUDFLARED= path).
#     WIRTH_RUN_LABEL names the results file.
# WIRTH_PLANT=allow-all or STUB_PLANT=<plant> run against a planted failure instead (see plant.sh).
: "${WIRTH_VENV:?set WIRTH_VENV to the venv with composio 0.36.2, pytest and httpx}"
backend="${WIRTH_BACKEND:-stub}"
guard=1; [ "$backend" = live ] && guard=0
xml="results-$backend${WIRTH_RUN_LABEL:+-$WIRTH_RUN_LABEL}.xml"
[ -n "${WIRTH_PLANT:-}" ] && xml="planted-$backend-$WIRTH_PLANT.xml"
[ -n "${STUB_PLANT:-}" ] && xml="planted-stub-$STUB_PLANT.xml"
cd "$(dirname "$0")" && exec env -i PATH="$WIRTH_VENV/bin:/usr/bin:/bin" \
  WIRTH_BACKEND="$backend" WIRTH_PLANT="${WIRTH_PLANT:-}" STUB_PLANT="${STUB_PLANT:-}" \
  WIRTH_RUN_LABEL="${WIRTH_RUN_LABEL:-}" COMPOSIO_API_KEY="${COMPOSIO_API_KEY:-}" \
  CLOUDFLARED="${CLOUDFLARED:-cloudflared}" HTTPS_PROXY="${HTTPS_PROXY:-}" NO_PROXY="${NO_PROXY:-}" \
  SSL_CERT_FILE="${SSL_CERT_FILE:-}" REQUESTS_CA_BUNDLE="${REQUESTS_CA_BUNDLE:-}" \
  WIRTH_APP_URL="${WIRTH_APP_URL:-}" WIRTH_APP_COOKIE="${WIRTH_APP_COOKIE:-}" WIRTH_TEE_PORT="${WIRTH_TEE_PORT:-}" \
  HOME="$PWD/scratch-pytest-home" LANG=C.UTF-8 WIRTH_GUARD=$guard WIRTH_GUARD_LOG="$PWD/guard-pytest.log" \
  COMPOSIO_DISABLE_TELEMETRY=true \
  "$WIRTH_VENV/bin/python" -m pytest --junitxml="$xml" "$@"
