#!/usr/bin/env bash
# Downloads and builds everything into $W (default ~/openshell-assay). The only step that uses the internet.
set -euo pipefail
HERE=$(cd "$(dirname "$0")" && pwd); W=${W:-$HOME/openshell-assay}; V=v0.1.15; mkdir -p "$W"/{bin,dl,pki}; cd "$W/dl"
base=https://github.com/ai-openshell/openshell/releases/download/$V
pids=(); for f in openshell-x86_64-unknown-linux-musl openshell-gateway-x86_64-unknown-linux-gnu openshell-sandbox-x86_64-unknown-linux-musl; do curl -fsSLO $base/$f.tar.gz & pids+=($!); done
for f in openshell-checksums openshell-gateway-checksums openshell-sandbox-checksums; do curl -fsSLO $base/$f-sha256.txt & pids+=($!); done
docker pull -q quay.io/ai-openshell/supervisor:0.1.15 & pids+=($!); for p in "${pids[@]}"; do wait $p; done
sha256sum --ignore-missing -c ./*-checksums-sha256.txt; for t in *.tar.gz; do tar xzf $t -C "$W/bin"; done
printf 'FROM python:3.12-slim\nRUN apt-get update -qq && apt-get install -y -qq curl ca-certificates >/dev/null\nRUN useradd -m sandbox\n' | docker build -q -t openshell-assay-agent:1 -
if [ ! -x "$W/bin/openshell-driver-docker" ]; then   # not published; the pinned commit locks OpenShell v0.1.15 (8805a42)
  [ -d "$W/desktop" ] || git clone -q https://github.com/ai-openshell/desktop "$W/desktop"; git -C "$W/desktop" checkout -q c56a2d2
  docker run --rm -v "$W/desktop":/w -v "$W/cargo":/usr/local/cargo/registry -v "$W/cargogit":/usr/local/cargo/git -w /w -e CARGO_PROFILE_DEV_DEBUG=0 rust:1.99.1-bookworm sh -c 'apt-get update -qq && apt-get install -y -qq protobuf-compiler libprotobuf-dev cmake clang >/dev/null 2>&1; cargo build --locked -p openshell-driver-docker 2>&1 | tail -3'
  cp "$W/desktop/target/debug/openshell-driver-docker" "$W/bin/"
fi
cd "$W/pki"; for c in good bad; do   # "bad" is a certificate authority OpenShell isn't told to trust
  openssl req -x509 -newkey rsa:2048 -nodes -keyout ca-$c.key -out ca-$c.pem -days 30 -subj "/CN=assay $c CA" -addext "keyUsage=critical,keyCertSign,cRLSign" 2>/dev/null
  openssl req -newkey rsa:2048 -nodes -keyout $c.key -out $c.csr -subj "/CN=api.assay.example" 2>/dev/null
  openssl x509 -req -in $c.csr -CA ca-$c.pem -CAkey ca-$c.key -CAcreateserial -out $c.pem -days 30 -extfile <(printf 'subjectAltName=DNS:api.assay.example,DNS:other.assay.example\nextendedKeyUsage=serverAuth\n') 2>/dev/null; done
cat ca-good.pem ca-bad.pem > ca-both.pem
grep -q api.assay.example /etc/hosts || echo "172.17.0.1 api.assay.example other.assay.example" | sudo tee -a /etc/hosts >/dev/null
"$W/bin/openshell" --version; echo "setup done in $W"
