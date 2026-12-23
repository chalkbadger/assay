#!/bin/bash
# Stage both releases, their source trees (for the example config and keys) and agctl next to these scripts.
set -eu; cd "$(dirname "$0")"
get(){ curl -fsSL -o "$2" "https://github.com/agentgateway/agentgateway/releases/download/$1/$3"; }
get v1.8.1 agentgateway-1.8.1 agentgateway-linux-amd64
get v1.9.0-alpha.1 agentgateway-1.9.0-alpha.1 agentgateway-linux-amd64
get v1.8.1 agctl agctl-linux-amd64
chmod +x agentgateway-1.8.1 agentgateway-1.9.0-alpha.1 agctl
sha256sum -c - <<'SUMS'
69ed119d794b772eaeab84e7384043a8557c3b336c7a1988284ad682549bb191  agentgateway-1.8.1
de8bbd5e625e612f85e014803ba661ce841fdac980946a7d3d9c81d58cfe3e93  agentgateway-1.9.0-alpha.1
74722d35feeb7c96c800ef232425bc2931ec6707a4a29aced97188c0e99db1b7  agctl
SUMS
for v in 1.8.1 1.9.0-alpha.1; do [ -d src-$v ] || git clone -q --depth 1 --branch v$v https://github.com/agentgateway/agentgateway src-$v; done
ln -sfn src-1.8.1 src
mkdir -p src-1.8.1/examples/mcp-authz-json; cp configs/json-log/config.yaml src-1.8.1/examples/mcp-authz-json/
for k in sub all nokey; do mkdir -p src-1.9.0-alpha.1/examples/mcp-authorization-listcache-$k; cp configs/listcache-$k/config.yaml src-1.9.0-alpha.1/examples/mcp-authorization-listcache-$k/; done
