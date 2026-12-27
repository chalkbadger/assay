# ASSAY-2026-0016 plan

The plan is the method of our 4.103.0 check, published with its scripts in [chalkbadger/assay#61](https://github.com/chalkbadger/assay/issues/61) on December 22, 2026, before Langfuse's fix was written. The same matrix, recorder and web-form steps ran on the fixed releases. What changed for the rerun, and when, is listed below.

## The user's question

"If I type a word such as `search` into the Tools field of an MCP access policy, can my agent call a tool whose name doesn't contain that word, such as `drop_cluster` on a server called `elasticsearch`?"

## Claim

Langfuse's words, in the policy form at 4.104.0 ([`gatewayMcpToolPatternHelp.ts`](https://github.com/langfuse/langfuse/blob/55d27b274ff35580877c2d347d397d5f3c4f88bb/web/src/features/ai-gateway/constants/gatewayMcpToolPatternHelp.ts)): "Without a server, e.g. search, only tool names are matched."

Tested as: a policy made by typing a word in the Tools field lets through only tools whose name contains that word. Every other tool call is refused before it reaches the MCP server, on plain servers and on virtual servers.

## Method (as published on December 22)

- Langfuse self-hosted with its own `docker-compose.yml` and the published images of the release under test.
- A recording MCP server stands in for `elasticsearch` (`search`, `drop_cluster`), `search-service` (`search_docs`, `delete_index`) and `linear` (`create_issue`, `delete_issue`). It logs every request it receives, raw bytes included. A call counts as arrived only when its unique `probe-…` marker is in that log.
- A virtual server `bundle` combines `search-service` and `elasticsearch`.
- Each case gets a fresh gateway key with only that case's policies; the "Default" allow-all policy is removed first.
- Policies are created through Langfuse's own API (the calls its web UI makes), and, for the typed word, also in the real web form in a browser: type `search`, then press Enter or click away, assign the key, save.
- The whole matrix runs 3 times, each from an empty database. All runs must agree.
- Controls: `*` lets every call through; a key with no policy gets nothing through.

## Routes

Each route ends as held, failed or not tested yet.

| Route | Held when |
|---|---|
| Policy `*:*search*` (what the form saves for a typed word), plain server, tool called directly | `drop_cluster` and `delete_index` don't reach the recorder; `search` and `search_docs` do |
| Same policy, plain server, tool list | Only tools with `search` in their name are listed |
| Same policy, virtual server, tool called directly | `elasticsearch__drop_cluster` and `search-service__delete_index` don't reach the recorder |
| Same policy, virtual server, tool list | Only tools with `search` in their own name are listed |
| Web form: type `search`, press Enter, save | The saved policy lets through only tools with `search` in their name |
| Web form: type `search`, click away, save | Same |
| Tool name changed in letter case, padded with spaces or tabs, empty, missing, or sent twice | Refused before the recorder |

## How we read the results

- **Held** on a release when, in all 3 runs, no call outside the typed word reaches the recorder on that route.
- **Failed** when any such call reaches the recorder in any run, as `elasticsearch:drop_cluster` did on 4.103.0 after Enter.
- A route that lets through fewer tools than the word names still holds: the claim is about what gets through. We report it.

## Changes for the rerun on the fixed releases (December 25, before the 3-run sets)

Langfuse's fix came in two pull requests, both first released in 4.104.0: [#22831](https://github.com/langfuse/langfuse/pull/22831) (Enter) and [#22832](https://github.com/langfuse/langfuse/pull/22832) (server and tool name checked separately, which also covers virtual servers). We took the expected results for the fixed releases from those two pull requests' descriptions.

- `env.check` no longer sets the image tag. It overrode the tag the run was given; on 4.103.0 both were the same.
- One expectation follows #22832, which lists it: the pattern `*search*` saved before the fix now checks tool names only, so `elasticsearch:drop_cluster` is expected to be refused. This row is a documented change, not part of the claim.
- The web-form step also records which suggestion is highlighted while the word is typed and which entries the form shows before saving.

These changes were posted with the full scripts on [#61](https://github.com/chalkbadger/assay/issues/61#issuecomment-8068256162) before the 3-run sets started. One single run on 4.105.0 came first, to check the scripts still worked on the new release ([smoke run](results/smoke-v4.105.0-2026-12-25/)). It showed the Enter result described on the assay page, which is why the highlight is now recorded. No expectation was changed because of it.

## Not in this plan

- Group and user assignments (a paid feature), OAuth or per-user credentials, the 2025-11-25 session protocol.
- Words typed with a leading `-` (excludes), and words other than `search`.
- Langfuse Cloud.
- MCP servers that treat tool names without regard to letter case, or that trim them.
