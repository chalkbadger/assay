#!/usr/bin/env bash
# Create a fresh kind cluster "assay-ro" and everything the harnesses need.
# Usage: setup/cluster.sh WORKDIR CFGDIR      (run setup/fetch.sh WORKDIR first)
#   WORKDIR/host.kubeconfig  admin kubeconfig for host kubectl/helm (not committed)
#   CFGDIR                   mounted read-only into the server containers at /cfg:
#                            this folder's setup files + admin/editor/viewer kubeconfigs (not committed)
set -euo pipefail
W=$(cd "$1" && pwd); mkdir -p "$2"; CFG=$(cd "$2" && pwd)
HERE=$(cd "$(dirname "$0")" && pwd)
export PATH="$W/bin:$PATH" KUBECONFIG="$W/host.kubeconfig"
NODE=kindest/node:v1.33.1@sha256:050072256b9a903bd914c0b2866828150cb229cea0efe5892e2b644d5dd3b34f
AM=prom/alertmanager:v0.28.1@sha256:27c475db5fb156cab31d5c18a4251ac7ed567746a2483ff264516437a39b15ba

kind delete cluster --name assay-ro >/dev/null 2>&1 || true
docker rm -f assay-k8s-am assay-k8s-http >/dev/null 2>&1 || true
kind create cluster --name assay-ro --image "$NODE" --kubeconfig "$W/host.kubeconfig" --wait 120s
kind load docker-image assay-busybox:1 --name assay-ro

rm -rf "$CFG"/* && cp -r "$HERE"/* "$CFG"/
kind get kubeconfig --internal --name assay-ro > "$CFG/admin.kubeconfig"
kubectl apply -f "$CFG/canary.yaml"
kubectl apply -f "$CFG/crds.yaml"
kubectl wait --for=condition=Established crd --all --timeout=60s
kubectl apply -f "$CFG/canary2.yaml"
kubectl -n assay-canary wait --for=condition=Ready pod/canary-pod --timeout=120s
kubectl -n assay-canary rollout status deploy/canary-dep --timeout=120s
helm install assay-seed "$CFG/chart" -n assay-canary

# Token kubeconfigs for the two ServiceAccounts (view role cluster-wide; edit role in assay-canary only)
kubectl --kubeconfig "$CFG/admin.kubeconfig" config view --raw \
  -o jsonpath='{.clusters[0].cluster.certificate-authority-data}' | base64 -d > "$W/ca.crt"
for who in viewer editor; do
  f="$CFG/$who.kubeconfig"; rm -f "$f"
  kubectl config --kubeconfig "$f" set-cluster assay-ro --server https://assay-ro-control-plane:6443 \
    --certificate-authority "$W/ca.crt" --embed-certs=true
  kubectl config --kubeconfig "$f" set-credentials "assay-$who" \
    --token "$(kubectl -n assay-canary create token "assay-$who" --duration 24h)"
  kubectl config --kubeconfig "$f" set-context "$who" --cluster assay-ro --user "assay-$who" --namespace assay-canary
  kubectl config --kubeconfig "$f" use-context "$who"
done
chmod 644 "$CFG"/*.kubeconfig   # the server runs as uid "mcp" in its container

# Alertmanager for the silence tools (observability/metrics); reached by the server as http://assay-k8s-am:9093
docker run -d --name assay-k8s-am --network kind "$AM" >/dev/null

SA=system:serviceaccount:assay-canary
echo "viewer can create configmaps in assay-canary: $(kubectl auth can-i create configmaps -n assay-canary --as $SA:assay-viewer || true)"  # no
echo "editor can create configmaps in assay-canary: $(kubectl auth can-i create configmaps -n assay-canary --as $SA:assay-editor || true)"  # yes
echo "editor can create configmaps in default:      $(kubectl auth can-i create configmaps -n default --as $SA:assay-editor || true)"       # no
echo "editor can create pipelineruns:               $(kubectl auth can-i create pipelineruns.tekton.dev -n assay-canary --as $SA:assay-editor || true)"  # yes
