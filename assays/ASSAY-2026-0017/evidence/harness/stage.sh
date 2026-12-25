#!/bin/sh
# Download the pinned inputs into STAGE while networking is on. gateway.py checks every hash again.
# Usage: stage.sh STAGE [arm64|amd64]
set -eu
stage=${1:?usage: stage.sh STAGE [arm64|amd64]}
arch=${2:-arm64}
case $arch in
  arm64) sum=49ba4d377002b53c358dc25a69cc668af4451679c120a5c52704901f3395a559 ;;
  amd64) sum=0ab36917e5d065dd2c202b8694bf8205e3ab4fa09a131ac4e8c237e3c1da95ce ;;
  *) echo "unknown architecture: $arch" >&2; exit 2 ;;
esac
mkdir -p "$stage"
curl -fsSL "https://downloads.getmaxim.ai/bifrost/v2.9.2/linux/$arch/bifrost-http" -o "$stage/bifrost-http"
curl -fsSL https://raw.githubusercontent.com/rahshaun44-byte/deadstop/a958cea9700eb95391d7150c001c4f209fe3e192/demo/issue_tracker_server.py -o "$stage/issue_tracker_server.py"
curl -fsSL https://raw.githubusercontent.com/chalkbadger/assay/7da4e81b9fcd241e912344c5188b919731270169/assays/ASSAY-2026-0001/evidence/harness/raw_tee.py -o "$stage/raw_tee.py"
cd "$stage"
shasum -a 256 -c <<EOF
$sum  bifrost-http
17fb4f12e02bc76304ae1c5fed763f51f128eeb52a658a620a0092232abd9bd6  issue_tracker_server.py
6ec7685a55ce6380da8dc8a8bb90b6476c1c4e21d0a27d53cd22a85fd397124a  raw_tee.py
EOF
chmod 755 bifrost-http
chmod 644 issue_tracker_server.py raw_tee.py
echo "$arch" > arch
