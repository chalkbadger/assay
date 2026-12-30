#!/bin/sh
# Runs INSIDE the guest: ASSAY-2026-0001's 128 published wrapper tests on macOS, its three planted failures, its own
# checks, and the comparison with the Linux results (wrap-suites.sh). Results go to $WIRTH_OUT.
#
# wrap_pins.py changes the tests' version pins and, because macOS has no /proc, how conftest.py finds the server's
# processes. tests-change.diff records it. Usage: wrap-replay.sh <folder of Linux results, or "published">
set -eu
: "${ASSAY_REF:=5af2b62685b3df35f6ce353aa4116a49d284452b}"
: "${DEADSTOP_REF:?}" "${DEADSTOP_TAG:?}"
export PATH="/opt/homebrew/bin:$PATH:/sbin:/usr/sbin"
mkdir ~/wrap && cd ~/wrap
git clone --quiet https://github.com/chalkbadger/assay.git
git -C assay checkout --quiet "$ASSAY_REF"
git clone --quiet --no-checkout https://github.com/rahshaun44-byte/deadstop.git
git -C deadstop checkout --quiet --detach "$DEADSTOP_REF"
"$(brew --prefix python@3.12)/bin/python3.12" -m venv venv
venv/bin/pip install --quiet --disable-pip-version-check -e ./deadstop pytest==9.2.0
evidence="$PWD/assay/assays/ASSAY-2026-0001/evidence"
cp "$evidence/harness/zz_wirth_nonet.py" venv/lib/python3.12/site-packages/
echo "import zz_wirth_nonet" > venv/lib/python3.12/site-packages/00_wirth_nonet.pth
{ echo "assay $(git -C assay rev-parse HEAD)"; echo "deadstop $(git -C deadstop rev-parse HEAD)"; venv/bin/pip freeze --disable-pip-version-check | grep -i pytest; } > "$WIRTH_OUT/wrap-versions.txt"

# Offline from here: only loopback is left. (tart exec doesn't use the network.)
for i in $(ifconfig -l); do [ "$i" = lo0 ] || sudo ifconfig "$i" down 2>/dev/null || true; done
if curl -s -m 5 -o /dev/null https://github.com; then echo "the network is still on" >&2; exit 2; fi
ping -c 1 -t 2 127.0.0.1 >/dev/null || { echo "no loopback" >&2; exit 2; }
echo "network off, loopback on" >> "$WIRTH_OUT/wrap-versions.txt"

exec sh ~/assay/wrap-suites.sh macos "$1" judged
