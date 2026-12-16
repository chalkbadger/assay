#!/bin/sh
# Runs every scenario for the agentgateway v1.8.1 mcpAuthorization claim. See README.md for setup.
# With WIRTH_PLANT set (see plant.sh), runs them against a planted failure instead and writes
# planted-<mode>.jsonl and planted-<mode>.xml; results.jsonl and results.xml are left alone.
: "${WIRTH_VENV:?set WIRTH_VENV to the venv with pytest and the network guard}"
: "${WIRTH_AGW_STAGE:?set WIRTH_AGW_STAGE to the folder holding agentgateway and issue_tracker_server.py}"
xml=results.xml
[ -n "${WIRTH_PLANT:-}" ] && xml="planted-$WIRTH_PLANT.xml"
cd "$(dirname "$0")" && exec env -i PATH="$WIRTH_VENV/bin:/usr/bin:/bin" \
  WIRTH_VENV="$WIRTH_VENV" WIRTH_AGW_STAGE="$WIRTH_AGW_STAGE" WIRTH_PLANT="${WIRTH_PLANT:-}" \
  HOME="$PWD/scratch-pytest-home" LANG=C.UTF-8 WIRTH_GUARD=1 WIRTH_GUARD_LOG="$PWD/guard-pytest.log" \
  "$WIRTH_VENV/bin/python" -m pytest --junitxml="$xml" "$@"
