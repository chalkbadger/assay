# The server under test: @modelcontextprotocol/server-filesystem 3.0.0 from npm, installed from the lockfile.
FROM node@sha256:57701ab7c5e907b8a28c043c4ae5dad66156fc2016bc05602f07d688cf2c0202
WORKDIR /app
COPY package.json package-lock.json ./
RUN npm ci --ignore-scripts --no-audit --no-fund \
 && test "$(node -p "require('./node_modules/@modelcontextprotocol/server-filesystem/package.json').version")" = 3.0.0
USER 1000:1000
ENTRYPOINT ["node", "/app/node_modules/@modelcontextprotocol/server-filesystem/dist/index.js"]
