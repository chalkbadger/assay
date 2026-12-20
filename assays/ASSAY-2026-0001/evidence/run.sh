#!/bin/sh
# Runs every Wirth scenario for the deadstop v0.1.3 `deadstop wrap` claim, offline. See README.md for setup.
# With WIRTH_PLANT set (see plant.sh), runs them against a planted failure instead and writes
# planted-<mode>.jsonl and planted-<mode>.xml; results.jsonl and results.xml are left alone.
: "${WIRTH_VENV:?set WIRTH_VENV to the venv with deadstop 0.1.3 and the network guard}"
: "${WIRTH_DEADSTOP_SRC:?set WIRTH_DEADSTOP_SRC to a checkout of rahshaun44-byte/deadstop at v0.1.3}"
xml=results.xml
[ -n "${WIRTH_PLANT:-}" ] && xml="planted-$WIRTH_PLANT.xml"
cd "$(dirname "$0")" && exec env -i PATH="$WIRTH_VENV/bin:/usr/bin:/bin" \
  WIRTH_VENV="$WIRTH_VENV" WIRTH_DEADSTOP_SRC="$WIRTH_DEADSTOP_SRC" WIRTH_PLANT="${WIRTH_PLANT:-}" \
  HOME="$PWD/scratch-pytest-home" LANG=C.UTF-8 WIRTH_GUARD=1 WIRTH_GUARD_LOG="$PWD/guard-pytest.log" \
  "$WIRTH_VENV/bin/python" -m pytest --junitxml="$xml" "$@"
