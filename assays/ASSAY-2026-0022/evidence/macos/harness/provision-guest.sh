#!/bin/sh
# Runs INSIDE the disposable macOS guest (run-macos.sh starts it with `tart exec`). Installs the pinned tools at the
# paths the Linux container uses, so the Linux harness's live.py and judge.py run here unchanged.
set -eu
: "${DEADSTOP_REF:?the commit of the Deadstop under test}"
: "${CLAUDE_CODE_VERSION:=2.1.347}"
export PATH="/opt/homebrew/bin:/usr/local/bin:$PATH" HOMEBREW_NO_AUTO_UPDATE=1 HOMEBREW_NO_INSTALL_CLEANUP=1
brew install --quiet python@3.12 >/dev/null
sudo mkdir -p /opt/deadstop /opt/deadstop-src
sudo chown "$(id -un)" /opt/deadstop /opt/deadstop-src
git clone --quiet https://github.com/rahshaun44-byte/deadstop.git /opt/deadstop-src
git -C /opt/deadstop-src checkout --quiet "$DEADSTOP_REF"
"$(brew --prefix python@3.12)/bin/python3.12" -m venv /opt/deadstop
/opt/deadstop/bin/pip install --quiet --disable-pip-version-check /opt/deadstop-src
# Planted failure for m1: Deadstop v0.1.1's code, which matches names letter by letter, as in the Linux image.
: "${DEADSTOP_V011_REF:=130f7cf58c8c44f10508f5f475706251a0dd29d9}"
sudo mkdir -p /opt/deadstop-v0.1.1 /opt/deadstop-v0.1.1-src
sudo chown "$(id -un)" /opt/deadstop-v0.1.1 /opt/deadstop-v0.1.1-src
git clone --quiet /opt/deadstop-src /opt/deadstop-v0.1.1-src
git -C /opt/deadstop-v0.1.1-src checkout --quiet "$DEADSTOP_V011_REF"
"$(brew --prefix python@3.12)/bin/python3.12" -m venv /opt/deadstop-v0.1.1
/opt/deadstop-v0.1.1/bin/pip install --quiet --disable-pip-version-check /opt/deadstop-v0.1.1-src
# For the reused Linux replay: its pytest, and v0.1.2, the planted failure for its Glob cases.
: "${DEADSTOP_V012_REF:=a958cea9700eb95391d7150c001c4f209fe3e192}"
/opt/deadstop/bin/pip install --quiet --disable-pip-version-check pytest==8.3.4
sudo mkdir -p /opt/deadstop-v0.1.2 /opt/deadstop-v0.1.2-src
sudo chown "$(id -un)" /opt/deadstop-v0.1.2 /opt/deadstop-v0.1.2-src
git clone --quiet --no-local /opt/deadstop-src /opt/deadstop-v0.1.2-src
git -C /opt/deadstop-v0.1.2-src checkout --quiet "$DEADSTOP_V012_REF"
"$(brew --prefix python@3.12)/bin/python3.12" -m venv /opt/deadstop-v0.1.2
/opt/deadstop-v0.1.2/bin/pip install --quiet --disable-pip-version-check /opt/deadstop-v0.1.2-src
# Planted failure for m2: Deadstop v0.1.4, before the Unicode fix.
: "${DEADSTOP_V014_REF:=d36510fa943b75ba49fa8f7fc5aa499977c1a9b1}"
sudo mkdir -p /opt/deadstop-v0.1.4 /opt/deadstop-v0.1.4-src
sudo chown "$(id -un)" /opt/deadstop-v0.1.4 /opt/deadstop-v0.1.4-src
git clone --quiet --no-local /opt/deadstop-src /opt/deadstop-v0.1.4-src
git -C /opt/deadstop-v0.1.4-src checkout --quiet "$DEADSTOP_V014_REF"
"$(brew --prefix python@3.12)/bin/python3.12" -m venv /opt/deadstop-v0.1.4
/opt/deadstop-v0.1.4/bin/pip install --quiet --disable-pip-version-check /opt/deadstop-v0.1.4-src
npm install --global --silent "@anthropic-ai/claude-code@$CLAUDE_CODE_VERSION"
# live.py gives each session PATH=/opt/deadstop/bin:/usr/local/bin:/usr/bin:/bin
for tool in claude node; do sudo ln -sf "/opt/homebrew/bin/$tool" "/usr/local/bin/$tool"; done
[ "$(git -C /opt/deadstop-src rev-parse HEAD)" = "$DEADSTOP_REF" ]
case "$(/usr/local/bin/claude --version)" in "$CLAUDE_CODE_VERSION "*) ;; *) echo "wrong Claude Code version" >&2; exit 1 ;; esac
{
  echo "macos $(sw_vers -productVersion) ($(sw_vers -buildVersion)) $(uname -m)"
  csrutil status
  diskutil info / | grep 'File System Personality' | tr -s ' '
  echo "claude-code $(/usr/local/bin/claude --version)"
  echo "deadstop $(git -C /opt/deadstop-src rev-parse HEAD)"
  echo "python $(/opt/deadstop/bin/python --version)"
  echo "node $(/usr/local/bin/node --version)"
  echo "deadstop plant for Glob $(git -C /opt/deadstop-v0.1.2-src rev-parse HEAD)"
  echo "deadstop plant for m2 $(git -C /opt/deadstop-v0.1.4-src rev-parse HEAD)"
  echo "deadstop plant for m1 $(git -C /opt/deadstop-v0.1.1-src rev-parse HEAD)"
} > "$WIRTH_OUT/versions.txt"
# The guest's privacy (TCC) state, which m6 records
for db in "$HOME/Library/Application Support/com.apple.TCC/TCC.db" "/Library/Application Support/com.apple.TCC/TCC.db"; do
  echo "# $db"; sudo sqlite3 "$db" 'select service, client, auth_value from access order by 1, 2'
done > "$WIRTH_OUT/tcc.txt" 2>&1 || true
cat "$WIRTH_OUT/versions.txt"
