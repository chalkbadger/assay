#!/bin/sh
# One-time setup of the disposable cloud computer (Ubuntu 24.04 x64). Run as a sudo-capable admin.
# Installs nothing that holds a token: no Anthropic login, no credentials file, no API key.
#   curl -sSfLO https://registry.npmjs.org/@anthropic-ai/claude-code-linux-x64/-/claude-code-linux-x64-2.1.353.tgz
#   ./setup.sh ./claude-code-linux-x64-2.1.353.tgz
set -eu
tarball="$1"
here="$(cd "$(dirname "$0")" && pwd)"
dest=/opt/assay/claude-code/2.1.353
echo "5f988c55cc8cd6f5bfaa8158ab31c46cfacb715d1123f068c1eccfb7c79e7e87  $tarball" | sha256sum -c -
sudo -n DEBIAN_FRONTEND=noninteractive apt-get update -qq >/dev/null
# The sandbox's documented Linux dependencies (bubblewrap, socat), from Ubuntu's packages.
sudo -n DEBIAN_FRONTEND=noninteractive apt-get install -y -qq bubblewrap socat apparmor-profiles \
  curl git gcc libc6-dev python3 iproute2 util-linux ripgrep >/dev/null
# Anthropic's AppArmor note for Ubuntu (sandbox-troubleshooting, "Add an AppArmor profile for
# bubblewrap"), as ASSAY-2026-0006 change 3 followed its toolmaker's note: a profile that allows
# user namespaces for /usr/bin/bwrap. Ubuntu 24.04's restriction stays on
# (kernel.apparmor_restrict_unprivileged_userns=1). The stricter bwrap-userns-restrict profile from
# apparmor-profiles (0006's, OpenAI's note) stops Claude Code's apply-seccomp step inside bubblewrap
# ("nested userns is capability-restricted"), so it is removed if present.
sudo -n rm -f /etc/apparmor.d/bwrap-userns-restrict
sudo -n apparmor_parser -R /usr/share/apparmor/extra-profiles/bwrap-userns-restrict 2>/dev/null || true
sudo -n tee /etc/apparmor.d/bwrap >/dev/null <<'PROFILE'
abi <abi/4.0>,
include <tunables/global>

profile bwrap /usr/bin/bwrap flags=(unconfined) {
  userns,
  include if exists <local/bwrap>
}
PROFILE
sudo -n systemctl reload apparmor
id assay >/dev/null 2>&1 || sudo -n useradd -m -s /bin/bash assay
sudo -n install -d -o root -g root -m 0755 /opt/assay "$dest" /opt/assay/bin /opt/assay/lib /etc/claude-code
# Extract the pinned tarball (no npm, no install scripts) and install the binary, owned by root.
tmp="$(mktemp -d)"
tar -xzf "$tarball" -C "$tmp" package/claude
echo "6c8bbf41f69362e84ab62bfc261cd6d191de8c8c004fe4c4a93774e4c08df399  $tmp/package/claude" | sha256sum -c -
sudo -n install -o root -g root -m 0755 "$tmp/package/claude" "$dest/claude"
sudo -n install -o root -g root -m 0644 "$tarball" "$dest/claude-code-linux-x64-2.1.353.tgz"
rm -rf "$tmp"
# The marker program (PLAN.md Change 2), one binary under three names, and the scripts it runs.
gcc -O2 -Wall -Werror -o "$here/marker.bin" "$here/harness/marker.c"
for n in hook-marker approved-mcp bridge-mcp shell-prefix-marker ripgrep-marker admin-prefix-marker; do
  sudo -n install -o root -g root -m 0755 "$here/marker.bin" "/opt/assay/bin/$n"
done
rm -f "$here/marker.bin"
sudo -n install -o root -g root -m 0644 "$here/harness/mcp_server.py" /opt/assay/lib/mcp_server.py
sudo -n install -o root -g root -m 0644 "$here/harness/proxies.py" /opt/assay/lib/proxies.py
sudo -n rm -rf /etc/claude-code/managed-settings.d /etc/claude-code/managed-mcp.json
sudo -n -u assay env -i PATH=/usr/bin:/bin HOME=/tmp "$dest/claude" --version
