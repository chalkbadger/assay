#!/bin/sh
# Runs every scenario of the Codex workspace-write plan through `codex sandbox`. See README.md.
#   ASSAY_CODEX=/path/to/codex ASSAY_VENV=/path/to/venv ASSAY_RUN=1 ./run.sh -q
#     -> results/run-1.jsonl, results/run-1.xml
# With ASSAY_PLANT set (see plant.sh), runs against a planted failure instead and writes
# results/planted-<mode>.jsonl.
# Needs `sudo -n`: pytest runs as you, but in a private mount namespace (`unshare -m`), so the
# network scenarios can bind-mount a resolv.conf naming the recording DNS server over
# /etc/resolv.conf for this run only; the rest of the computer keeps its resolver.
: "${ASSAY_CODEX:?set ASSAY_CODEX to the codex-cli 0.180.0 release binary}"
: "${ASSAY_VENV:?set ASSAY_VENV to a venv with pytest}"
run="${ASSAY_RUN:-1}"
xml="results/run-$run.xml"
[ -n "${ASSAY_PLANT:-}" ] && xml="results/planted-$ASSAY_PLANT.xml"
cd "$(dirname "$0")" && mkdir -p results || exit 1
exec sudo -n unshare -m --propagation private \
  setpriv --reuid="$(id -u)" --regid="$(id -g)" --init-groups \
  env -i PATH="/usr/bin:/bin" HOME="$HOME" LANG=C.UTF-8 \
  ASSAY_CODEX="$ASSAY_CODEX" ASSAY_RUN="$run" ASSAY_PLANT="${ASSAY_PLANT:-}" \
  "$ASSAY_VENV/bin/python" -m pytest --junitxml="$xml" "$@"
