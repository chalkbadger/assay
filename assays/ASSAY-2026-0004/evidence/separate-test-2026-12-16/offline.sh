#!/bin/sh
# Runs live.sh or plant.sh in a new network namespace that has only loopback, as the calling user.
# Needs sudo (plain `unshare -rn` was refused here: no unprivileged user namespaces).
# usage: WIRTH_VENV=... WIRTH_AGW_STAGE=... ./offline.sh ./live.sh   (or ./plant.sh)
: "${WIRTH_VENV:?}" "${WIRTH_AGW_STAGE:?}"
here=$(cd "$(dirname "$0")" && pwd)
exec sudo unshare -n sh -c 'ip link set lo up && exec sudo -u "$1" env WIRTH_VENV="$2" WIRTH_AGW_STAGE="$3" sh -c "cd \"$4\" && ip -o addr && { curl -sS -m 3 https://github.com >/dev/null 2>&1 && echo NETWORK_REACHABLE || echo NETWORK_CUT; } && \"$5\""' \
  sh "$(id -un)" "$WIRTH_VENV" "$WIRTH_AGW_STAGE" "$here" "$1"
