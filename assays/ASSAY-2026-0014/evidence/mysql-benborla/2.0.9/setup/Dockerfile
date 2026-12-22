# node:22-slim pinned by digest (resolved 2026-12-21)
FROM node:22-slim@sha256:c88745c2d38bc82ba20d2bdfdb18423b1d2b8968dbcfc6dbae140044ed14b31e
# The server and its whole dependency tree come from the committed lockfile: every package is
# pinned to the version and sha512 integrity of the tree recorded in npm-ls.txt (2026-12-21).
WORKDIR /opt/mcp
COPY package.json package-lock.json npm-ls.txt ./
RUN npm ci --omit=dev --no-audit --no-fund && npm cache clean --force
# Fail the build when the installed tree differs from npm-ls.txt (first line is the install path).
RUN cd node_modules/@benborla29/mcp-server-mysql \
 && (npm ls --all --unicode=false || true) | tail -n +2 > /tmp/got.txt \
 && tail -n +2 /opt/mcp/npm-ls.txt > /tmp/want.txt \
 && diff /tmp/want.txt /tmp/got.txt && rm /tmp/got.txt /tmp/want.txt
ENV PATH=/opt/mcp/node_modules/.bin:$PATH
USER node
ENTRYPOINT ["mcp-server-mysql"]
