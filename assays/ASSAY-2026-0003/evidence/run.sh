#!/bin/sh
# Runs this assay's scenarios against prismor v1.91.5, offline. See README.md for setup.
: "${WIRTH_VENV:?set WIRTH_VENV to the venv with prismor 1.91.5 and the network guard}"
: "${WIRTH_PRISMOR_SRC:?set WIRTH_PRISMOR_SRC to a checkout of PrismorSec/prismor at v1.91.5}"
cd "$(dirname "$0")" && exec env -i PATH="$WIRTH_VENV/bin:/usr/bin:/bin" \
  WIRTH_VENV="$WIRTH_VENV" WIRTH_PRISMOR_SRC="$WIRTH_PRISMOR_SRC" \
  WIRTH_EXPECT_VERSION="${WIRTH_EXPECT_VERSION:-1.91.5}" WIRTH_PLANT="${WIRTH_PLANT:-}" HOME="$PWD/scratch-pytest-home" WIRTH_GUARD=1 WIRTH_GUARD_LOG="$PWD/guard-pytest.log" \
  "$WIRTH_VENV/bin/python" -m pytest --junitxml=results.xml "$@"
