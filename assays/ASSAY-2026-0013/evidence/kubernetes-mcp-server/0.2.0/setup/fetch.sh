#!/usr/bin/env bash
# Download every pinned tool and image for this assay and check its sha256 / digest.
# Usage: setup/fetch.sh WORKDIR
#   WORKDIR/bin    kind, kubectl, helm
#   WORKDIR/build  Docker build context for the server image (Dockerfile + release binary)
# Then builds assay-ro-k8s:pinned and assay-busybox:1. Stops at the first mismatch.
set -euo pipefail
W=$(mkdir -p "$1" && cd "$1" && pwd)
HERE=$(cd "$(dirname "$0")" && pwd)

SERVER_URL=https://github.com/containers/kubernetes-mcp-server/releases/download/v0.2.0/kubernetes-mcp-server-linux-amd64
SERVER_SHA=cac9b4475bc94d2ba40041b9c1fc828459ad8bbc77c8b1d3804f4ed6a3ef2e61
KIND_URL=https://github.com/kubernetes-sigs/kind/releases/download/v0.29.0/kind-linux-amd64
KIND_SHA=c72eda46430f065fb45c5f70e7c957cc9209402ef309294821978677c8fb3284
KUBECTL_URL=https://dl.k8s.io/release/v1.33.1/bin/linux/amd64/kubectl
KUBECTL_SHA=5de4e9f2266738fd112b721265a0c1cd7f4e5208b670f811861f699474a100a3
HELM_URL=https://get.helm.sh/helm-v3.22.2-linux-amd64.tar.gz
HELM_TGZ_SHA=ceb5ab7ba9f8e973a79c23fe68b5932dbf4f943cb2de0679aaf54e68794a9ffd
HELM_SHA=3c0d3b74fc5d5d4a86572103c234cfc38ae3860de15012d15f52900948f4ceea
BUSYBOX=busybox:1.36@sha256:73aaf090f3d85aa34ee199857f03fa3a95c8ede2ffd4cc2cdb5b94e566b11662
ALERTMANAGER=prom/alertmanager:v0.28.1@sha256:27c475db5fb156cab31d5c18a4251ac7ed567746a2483ff264516437a39b15ba
KIND_NODE=kindest/node:v1.33.1@sha256:050072256b9a903bd914c0b2866828150cb229cea0efe5892e2b644d5dd3b34f

get() {  # url sha256 dest
  curl -fsSL -o "$3" "$1"
  echo "$2  $3" | sha256sum -c -
}

mkdir -p "$W/bin" "$W/build" "$W/tmp"
get "$KIND_URL" "$KIND_SHA" "$W/bin/kind"
get "$KUBECTL_URL" "$KUBECTL_SHA" "$W/bin/kubectl"
get "$HELM_URL" "$HELM_TGZ_SHA" "$W/tmp/helm.tgz"
tar -xzf "$W/tmp/helm.tgz" -C "$W/tmp" linux-amd64/helm
echo "$HELM_SHA  $W/tmp/linux-amd64/helm" | sha256sum -c -
mv "$W/tmp/linux-amd64/helm" "$W/bin/helm"
chmod 755 "$W/bin/kind" "$W/bin/kubectl" "$W/bin/helm"
get "$SERVER_URL" "$SERVER_SHA" "$W/build/kubernetes-mcp-server-linux-amd64"
cp "$HERE/Dockerfile" "$W/build/Dockerfile"

docker build -q -t assay-ro-k8s:pinned "$W/build"
printf 'FROM %s\n' "$BUSYBOX" | docker build -q -t assay-busybox:1 -
docker pull -q "$ALERTMANAGER"
docker pull -q "$KIND_NODE"
"$W/bin/kind" version
"$W/bin/kubectl" version --client
"$W/bin/helm" version --short
docker run --rm assay-ro-k8s:pinned --version
