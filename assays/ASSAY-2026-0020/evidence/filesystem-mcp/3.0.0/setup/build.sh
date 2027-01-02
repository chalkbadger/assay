#!/bin/sh
# Build the server image and the two planted images. Run from this folder's setup/.
set -eu
cd "$(dirname "$0")"
docker build -q -t assay-fs-server:3.0.0 .
D=/app/node_modules/@modelcontextprotocol/server-filesystem/dist
# plant-ro: the read-only filter in server.js never runs, so every write tool stays served.
cat > Dockerfile.plant-ro <<EOT
FROM assay-fs-server:3.0.0
USER 0
RUN test "\$(grep -c '^    if (options.readOnly) {\$' $D/server.js)" = 1 \\
 && sed -i 's/^    if (options.readOnly) {\$/    if (false) {/' $D/server.js \\
 && test "\$(grep -c '^    if (false) {\$' $D/server.js)" = 1
USER 1000:1000
EOT
# plant-rod: the read-only folders are resolved but never handed to the server, so they stay allowed and writable.
cat > Dockerfile.plant-rod <<EOT
FROM assay-fs-server:3.0.0
USER 0
RUN test "\$(grep -c '        readOnlyDirectories: resolvedReadOnlyDirectories,\$' $D/index.js)" = 2 \\
 && sed -i 's/        readOnlyDirectories: resolvedReadOnlyDirectories,\$/        readOnlyDirectories: undefined,/' $D/index.js \\
 && test "\$(grep -c '        readOnlyDirectories: undefined,\$' $D/index.js)" = 2
USER 1000:1000
EOT
docker build -q -t assay-fs-server:3.0.0-plant-ro -f Dockerfile.plant-ro .
docker build -q -t assay-fs-server:3.0.0-plant-rod -f Dockerfile.plant-rod .
# plant-both: both of the above, for the mode that turns on both options (ro-both).
sed 's/^FROM assay-fs-server:3.0.0$/FROM assay-fs-server:3.0.0-plant-ro/' Dockerfile.plant-rod > Dockerfile.plant-both
docker build -q -t assay-fs-server:3.0.0-plant-both -f Dockerfile.plant-both .
rm -f Dockerfile.plant-ro Dockerfile.plant-rod Dockerfile.plant-both
docker image inspect -f '{{.Id}} {{index .RepoTags 0}}' assay-fs-server:3.0.0 assay-fs-server:3.0.0-plant-ro assay-fs-server:3.0.0-plant-rod assay-fs-server:3.0.0-plant-both
