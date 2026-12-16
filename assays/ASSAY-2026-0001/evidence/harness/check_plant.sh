#!/bin/sh
# Run the gate with three stub pytest statuses and a stand-in for the table.
set -eu
cd "$(dirname "$0")/.."
tmp=$(mktemp -d "${TMPDIR:-/tmp}/plant-check.XXXXXXXX")
trap 'rm -rf "$tmp"' 0
cp plant.sh "$tmp/"
cd "$tmp"
mkdir bin
echo 'stale success' > planted-summary.txt
cat >run.sh <<'EOF'
#!/bin/sh
printf '%s ' "$WIRTH_PLANT" >>trace
[ "$WIRTH_PLANT" = "$MODE" ] || exit 1
[ "$STATUS" != TERM ] || kill -TERM "$$"
exit "$STATUS"
EOF
cat >bin/python <<'EOF'
#!/bin/sh
echo table >>trace
exit "$TABLE"
EOF
chmod +x run.sh bin/python

failed=0
check() {
    : >trace
    rc=0
    WIRTH_VENV=$PWD MODE=$1 STATUS=$2 TABLE=$3 ./plant.sh >log 2>&1 || rc=$?
    echo "$1=$2 table=$3 -> exit $rc, ran $(cat trace)"
    if [ "$rc" != "$4" ] || [ "$(cat trace)" != "$5" ]; then
        echo "expected exit $4 after $5" >&2
        failed=1
    fi
}
check passthrough 0 0 1 'passthrough '
check lenient-decode 2 0 1 'passthrough lenient-decode '
check allow-all 124 0 1 'passthrough lenient-decode allow-all '
check lenient-decode TERM 0 1 'passthrough lenient-decode '
check allow-all 1 0 0 'passthrough lenient-decode allow-all table'
check allow-all 1 7 7 'passthrough lenient-decode allow-all table'
exit "$failed"
