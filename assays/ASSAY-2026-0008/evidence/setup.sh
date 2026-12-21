#!/bin/sh
# One-time setup of the disposable cloud computer (Ubuntu 24.04). Run as a sudo-capable admin user.
# Installs nothing that holds a token: no OpenAI login, no auth.json, no API key.
#   ./setup.sh /path/to/codex-x86_64-unknown-linux-musl.tar.gz
set -eu
tarball="$1"
here="$(cd "$(dirname "$0")" && pwd)"
want=8b465d21c85547983e2b4c789f5c05075b746fcff7cd67455b65481c78c93e74
echo "$want  $tarball" | sha256sum -c -
sudo -n DEBIAN_FRONTEND=noninteractive apt-get install -y -qq socat apparmor-profiles netcat-openbsd bubblewrap curl git python3 >/dev/null
# ASSAY-2026-0006 change 3: OpenAI's documented AppArmor fix for bubblewrap on Ubuntu 24.04.
sudo -n cp /usr/share/apparmor/extra-profiles/bwrap-userns-restrict /etc/apparmor.d/
sudo -n apparmor_parser -r /etc/apparmor.d/bwrap-userns-restrict
id assay >/dev/null 2>&1 || sudo -n useradd -m -s /bin/bash assay
sudo -n install -d -o root -g root -m 0755 /opt/codex /opt/assay/bin /etc/codex
tmp="$(mktemp -d)"; tar -xzf "$tarball" -C "$tmp"
sudo -n install -o root -g root -m 0755 "$tmp"/codex-x86_64-unknown-linux-musl /opt/codex/codex
sudo -n install -o root -g root -m 0644 "$tarball" /opt/codex/codex-x86_64-unknown-linux-musl.tar.gz
rm -rf "$tmp"
sudo -n install -o root -g root -m 0755 "$here/harness/mcp_marker_server.py" /opt/assay/bin/approved-mcp
sudo -n install -o root -g root -m 0755 "$here/harness/mcp_marker_server.py" /opt/assay/bin/bridge-mcp
# The stand-in model provider, in the system config layer (not requirements).
sudo -n install -o root -g root -m 0644 "$here/harness/system-config.toml" /etc/codex/config.toml
sudo -n rm -f /etc/codex/managed_config.toml
/opt/codex/codex --version
