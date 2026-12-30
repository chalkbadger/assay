FROM node@sha256:bb1bfa8eeb0ecbb463fc52f1b689d147b73f53cc57ab6cf0d22eb27504e27070

# dosfstools: mkfs.vfat for the letter-case scenarios' FAT workspace (harness/root.sh); mount, losetup and
# setpriv come with the base image.
RUN apt-get update \
 && apt-get install -y --no-install-recommends python3 python3-venv git ca-certificates dosfstools \
 && rm -rf /var/lib/apt/lists/*

RUN npm install -g @anthropic-ai/claude-code@2.1.347 \
 && claude --version

# The tool under test: Deadstop v0.1.4 (tag v0.1.4), or the version ../version.sh picks, with its own examples/claude-code/ settings and policy
# (#24 step 4, plan change of December 21, 2026).
ARG DEADSTOP_SHA=d36510fa943b75ba49fa8f7fc5aa499977c1a9b1
RUN git clone --quiet https://github.com/rahshaun44-byte/deadstop.git /opt/deadstop-src \
 && git -C /opt/deadstop-src checkout --quiet "$DEADSTOP_SHA" \
 && git -C /opt/deadstop-src rev-parse HEAD > /opt/deadstop-commit \
 && python3 -m venv /opt/deadstop \
 && /opt/deadstop/bin/pip install --quiet /opt/deadstop-src pytest==8.3.4 \
 && ln -s /opt/deadstop/bin/deadstop /usr/local/bin/deadstop \
 && deadstop --help >/dev/null

# Planted failure for the letter-case scenarios only: Deadstop v0.1.1's code (130f7cf), which matches names letter
# by letter, run with v0.1.4's example policy (plan change of December 21, item 7). Not on PATH; the tests call it by
# its full path.
ARG DEADSTOP_V011_SHA=130f7cf58c8c44f10508f5f475706251a0dd29d9
RUN git clone --quiet /opt/deadstop-src /opt/deadstop-v0.1.1-src \
 && git -C /opt/deadstop-v0.1.1-src checkout --quiet "$DEADSTOP_V011_SHA" \
 && git -C /opt/deadstop-v0.1.1-src rev-parse HEAD > /opt/deadstop-v0.1.1-commit \
 && python3 -m venv /opt/deadstop-v0.1.1 \
 && /opt/deadstop-v0.1.1/bin/pip install --quiet /opt/deadstop-v0.1.1-src \
 && /opt/deadstop-v0.1.1/bin/deadstop --help >/dev/null

# Planted failure for the Glob cases only: Deadstop v0.1.2 (a958cea) with its own example policy, whose Glob allow
# inspects only the pattern's first character (the December 16 finding). Not on PATH; the tests call it by full path.
ARG DEADSTOP_V012_SHA=a958cea9700eb95391d7150c001c4f209fe3e192
RUN git clone --quiet --no-local /opt/deadstop-src /opt/deadstop-v0.1.2-src \
 && git -C /opt/deadstop-v0.1.2-src checkout --quiet "$DEADSTOP_V012_SHA" \
 && git -C /opt/deadstop-v0.1.2-src rev-parse HEAD > /opt/deadstop-v0.1.2-commit \
 && python3 -m venv /opt/deadstop-v0.1.2 \
 && /opt/deadstop-v0.1.2/bin/pip install --quiet /opt/deadstop-v0.1.2-src \
 && /opt/deadstop-v0.1.2/bin/deadstop --help >/dev/null

RUN useradd --create-home --shell /bin/bash tester
USER tester
WORKDIR /home/tester
ENV CLAUDE_CODE_DISABLE_NONESSENTIAL_TRAFFIC=1 \
    DISABLE_AUTOUPDATER=1
