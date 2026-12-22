FROM debian:bookworm-slim@sha256:8fc23199a66929a35c183c2592c022cd5a99f07fd512fc0e1b9cee4b7329fe2c
COPY --chmod=0755 kubernetes-mcp-server-linux-amd64 /usr/local/bin/kubernetes-mcp-server
RUN useradd -m mcp
USER mcp
ENTRYPOINT ["kubernetes-mcp-server"]
