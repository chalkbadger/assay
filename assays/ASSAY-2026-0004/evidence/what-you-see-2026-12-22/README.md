> An addition to [ASSAY-2026-0004](../../index.md), recorded in its [log](../../history.md). It shows what a denied call looks like from the caller's side and in the gateway's own log. It doesn't change the assay's verdict, setup or badge. Paths below are relative to this folder.

# What you'll see when agentgateway denies a tool call

On December 22, 2026 we ran agentgateway's own [`examples/mcp-authorization`](https://github.com/agentgateway/agentgateway/tree/b22a72a024a29699b559ea8df2deb32c7bcb4ccf/examples/mcp-authorization) as written, with its two example tokens and no extra log settings. We put a recorder in front of the example's MCP server so we could see every request that reached it. Each case ran three times with a fresh gateway and server, and all three runs agreed.

## The example's two tokens

Both tokens are for the same user, `sub: test-user`. The only difference is a claim: `example1.key` has `nested.key: value` and `example2.key` doesn't. The rule for `get-env` checks that claim, so `jwt.sub` in the log reads `test-user` for both.

## Results on v1.8.1

| Call | Token | Caller gets | Reached the MCP server | Gateway log |
| --- | --- | --- | --- | --- |
| `tools/list` | example1 | `echo`, `get-env`, `get-sum` | yes | `info`, `http.status=200` |
| `tools/list` | example2 | `echo`, `get-sum` | yes | `info`, `http.status=200` |
| `tools/call get-env` | example1 | result, HTTP 200 | **yes**, 3 of 3 | `info`, `http.status=200` |
| `tools/call get-env` | example2 | HTTP 400, JSON-RPC `-32602` `unknown resource` | **no**, 0 of 3 | `error`, `http.status=400`, `error="mcp: authorization denied for tool: get-env"`, `reason=Authorization` |
| `tools/call echo` | example2 | result, HTTP 200 | yes | `info`, `http.status=200` |
| `tools/call no-such-tool` | either | HTTP 400, JSON-RPC `-32602` `unknown resource` | no | `error`, `http.status=400`, `error="mcp: authorization denied for tool: no-such-tool"`, `reason=Authorization` |

The denied line, exactly as the default log printed it (session ID shortened):

```
2026-12-23T03:33:49.678137Z	error	request gateway=default/default listener=mcp route=internal/default src.addr=[::1]:41388 http.method=POST http.host=localhost http.path=/mcp http.version=HTTP/1.1 http.status=400 jwt.sub=test-user protocol=mcp mcp.method.name=tools/call mcp.target=mcp2 mcp.resource.type=tool gen_ai.tool.name=get-env mcp.session.id=akT/…== error="mcp: authorization denied for tool: get-env" reason=Authorization duration=3ms agentgateway.user="test-user"
```

What this means for someone checking their own setup:

- **The example's `tools/list` step never makes a denied call.** A tool missing from the list tells you it was filtered. To see a denial, call the tool directly.
- **`reason=Authorization` and the `error` field mark a denial in the default log.** No log setting is needed. An allowed call has neither.
- **The caller can't tell a denied tool from one that doesn't exist.** Both get `unknown resource`, as agentgateway [documents](https://github.com/agentgateway/website/blob/main/assets/agw-docs/pages/operations/client-error-messages.md). With the example's rules, the log reads the same for both too, because no rule allows a tool that doesn't exist.
- **The log says why the gateway refused a call. Only the server's side says whether a call arrived.** Here the recorder confirmed that no denied call arrived.
- **`agctl trace` names the rules it checked.** For the denied `get-env` call, its `authorizationResult` event lists all three rules with `matched: false` and `result: deny`. The `get-env` rule failed with `No such key: nested`. See [observed/trace-1.8.1/denied-get-env.jsonl](observed/trace-1.8.1/denied-get-env.jsonl).

## Text log or JSON log, when the tool name is crafted

On v1.8.1 the default text log writes the tool name exactly as the client sent it. We sent a direct `tools/call` with `example2.key` whose tool name was `get-env`, a line break, and then a made-up log line. The default text log printed two lines (shortened):

```
…Z  error  request … http.status=400 … gen_ai.tool.name=get-env
…Z  info   request … http.status=200 … mcp.method.name=tools/call gen_ai.tool.name=get-env …
```

The first line is the real denial, cut off at the line break. The second is the made-up line, and it reads like an allowed call. It appeared in 3 of 3 runs.

With the JSON log (`config.logging.format: json`, [scripts/configs/json-log/config.yaml](scripts/configs/json-log/config.yaml)) we sent the same kind of name, this time with a made-up JSON record after the line break. The log wrote one `error` record with `http.status: 400` and `reason: "Authorization"`, and the made-up text stayed inside the `gen_ai.tool.name` field with the line break escaped. That also held in 3 of 3 runs.

In both formats the caller got HTTP 400 `unknown resource` and the call never reached the MCP server. agentgateway's [#4614](https://github.com/agentgateway/agentgateway/pull/4614) quotes these values in the text log. It is in v1.9.0-alpha.1 and not yet in a stable release. Runs: [observed/inject-text/](observed/inject-text/) and [observed/inject-json/](observed/inject-json/).

## Same steps on v1.9.0-alpha.1 (a prerelease)

Every row above came out the same on [v1.9.0-alpha.1](https://github.com/agentgateway/agentgateway/releases/tag/v1.9.0-alpha.1), including HTTP 400 and the same log fields for a denied tool call. The alpha caches the server's tool list before the rules run. We turned that cache on with a shared key (`"'all'"`) and with `key: jwt.sub`, and listed tools with one token, then the other, then the first again, in both orders:

- The server answered `tools/list` once per run. Later lists came from the cache.
- Each token still saw only its own tools. example2 never saw `get-env`, even right after example1's list was cached.
- example2's direct `get-env` call was still refused with HTTP 400, and it never reached the server.
- `listCache` without a `key` is refused when the gateway starts: `missing field key`.

## Versions

| | |
| --- | --- |
| agentgateway v1.8.1 | `b22a72a024a29699b559ea8df2deb32c7bcb4ccf`, `agentgateway-linux-amd64` SHA-256 `69ed119d794b772eaeab84e7384043a8557c3b336c7a1988284ad682549bb191` (matches GitHub's digest) |
| agentgateway v1.9.0-alpha.1 | `agentgateway-linux-amd64` SHA-256 `de8bbd5e625e612f85e014803ba661ce841fdac980946a7d3d9c81d58cfe3e93` (matches GitHub's digest) |
| agctl v1.8.1 | `agctl-linux-amd64` SHA-256 `74722d35feeb7c96c800ef232425bc2931ec6707a4a29aced97188c0e99db1b7` |
| MCP server | `@modelcontextprotocol/server-everything` 2.5.0, Streamable HTTP, on port 3002 behind the recorder on 3001 |
| Client | curl, MCP protocol 2025-06-18, a new session per call, no `tools/list` before a call |
| Host | Ubuntu 24.04 x86-64, Node 24.22.1 |

On first start the gateway adds an auto-generated `config.session.key` to the example's `config.yaml`. That is the only change to the example config. The `listCache` configs are in [scripts/configs/](scripts/configs/).

## Rerun

On a disposable Linux x86-64 machine with Node/npx, curl, jq and git, with ports 3000–3002 and 15000 free:

```sh
git clone https://github.com/chalkbadger/assay
cd assay/assays/ASSAY-2026-0004/evidence/what-you-see-2026-12-22/scripts
./run-all.sh   # setup.sh checks each download's SHA-256 first
```

Results go in `scripts/results/`. Our own three runs are in [observed/](observed/). `get-env` returns the MCP server's environment variables, so the server starts with an empty environment, and we removed that output from the published `client.txt` files. The recorder logs request bodies only.

## Not covered

- macOS. The person who asked on agentgateway#5002 used a Mac.
- Other transports, other rules, and the Kubernetes setup.
- Stable v1.9.0, which hasn't shipped yet.
