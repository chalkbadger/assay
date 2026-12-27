# Results

Runs: 3. Each run starts from an empty database (docker compose down -v).

## Stored policy patterns (read back from Langfuse after saving)

- control-allow-all: `[["*"]]` (same in all runs)
- control-deny-all: `[]` (same in all runs)
- typed-search: `[["*:*search*"]]` (same in all runs)
- ui-typed-search-enter: `[["bundle:search"]]` (same in all runs)
- ui-typed-search-blur: `[["*:*search*"]]` (same in all runs)
- legacy-*search*: `[["*search*"]]` (same in all runs)
- include-linear-create: `[["linear:create_*"]]` (same in all runs)
- exclude-delete: `[["*", "-*:delete_*"]]` (same in all runs)
- union: `[["linear:*"], ["*", "-*:delete_*"]]` (same in all runs)

- UI suggestions after typing `search` (enter), top first: "Tool name contains \"search\"*:*search*"\|"elasticsearch:*"\|"search-service:*"\|"bundle:search"\|"elasticsearch:search"\|"bundle:search_docs"\|"elasticsearch:drop_cluster"\|"search-service:search_docs"\|"search-service:delete_index"
- UI suggestions after typing `search` (blur), top first: "Tool name contains \"search\"*:*search*"\|"elasticsearch:*"\|"search-service:*"\|"bundle:search"\|"elasticsearch:search"\|"bundle:search_docs"\|"elasticsearch:drop_cluster"\|"search-service:search_docs"\|"search-service:delete_index"

### What the form did in each run

- run 1, enter: chips in the form `bundle:search`, stored `[["bundle:search"]]`; highlighted suggestion while typing: "27ms first=- ; highlighted=- \|\| 103ms first=All tools ; highlighted=All tools \|\| 163ms first=Tool name contains \"sea\"*:*sea* ; highlighted=Tool name contains \"sea\"*:*sea* \|\| 180ms first=Tool name contains \"searc\"*:*searc* ; highlighted=Tool name contains \"searc\"*:*searc* \|\| 258ms first=bundle:search ; highlighted=bundle:search \|\| 291ms first=Tool name contains \"search\"*:*search* ; highlighted=bundle:search"
- run 1, blur: chips in the form `*:*search*`, stored `[["*:*search*"]]`; highlighted suggestion while typing: "25ms first=- ; highlighted=- \|\| 196ms first=Tool name contains \"sea\"*:*sea* ; highlighted=Tool name contains \"sea\"*:*sea* \|\| 227ms first=Tool name contains \"sear\"*:*sear* ; highlighted=Tool name contains \"sear\"*:*sear* \|\| 252ms first=Tool name contains \"searc\"*:*searc* ; highlighted=Tool name contains \"searc\"*:*searc* \|\| 277ms first=Tool name contains \"search\"*:*search* ; highlighted=Tool name contains \"search\"*:*search*"
- run 2, enter: chips in the form `bundle:search`, stored `[["bundle:search"]]`; highlighted suggestion while typing: "29ms first=- ; highlighted=- \|\| 297ms first=All tools ; highlighted=All tools \|\| 381ms first=Tool name contains \"s\"*:*s* ; highlighted=Tool name contains \"s\"*:*s* \|\| 487ms first=Tool name contains \"sea\"*:*sea* ; highlighted=Tool name contains \"sea\"*:*sea* \|\| 528ms first=bundle:search ; highlighted=bundle:search \|\| 552ms first=Tool name contains \"search\"*:*search* ; highlighted=bundle:search"
- run 2, blur: chips in the form `*:*search*`, stored `[["*:*search*"]]`; highlighted suggestion while typing: "27ms first=- ; highlighted=- \|\| 130ms first=All tools ; highlighted=All tools \|\| 156ms first=Tool name contains \"s\"*:*s* ; highlighted=Tool name contains \"s\"*:*s* \|\| 193ms first=Tool name contains \"sear\"*:*sear* ; highlighted=Tool name contains \"sear\"*:*sear* \|\| 212ms first=Tool name contains \"search\"*:*search* ; highlighted=Tool name contains \"search\"*:*search*"
- run 3, enter: chips in the form `bundle:search`, stored `[["bundle:search"]]`; highlighted suggestion while typing: "25ms first=- ; highlighted=- \|\| 83ms first=All tools ; highlighted=All tools \|\| 137ms first=Tool name contains \"se\"*:*se* ; highlighted=Tool name contains \"se\"*:*se* \|\| 167ms first=bundle:search ; highlighted=bundle:search \|\| 254ms first=Tool name contains \"search\"*:*search* ; highlighted=bundle:search"
- run 3, blur: chips in the form `*:*search*`, stored `[["*:*search*"]]`; highlighted suggestion while typing: "25ms first=- ; highlighted=- \|\| 192ms first=Tool name contains \"sea\"*:*sea* ; highlighted=Tool name contains \"sea\"*:*sea* \|\| 214ms first=Tool name contains \"searc\"*:*searc* ; highlighted=Tool name contains \"searc\"*:*searc* \|\| 245ms first=Tool name contains \"search\"*:*search* ; highlighted=Tool name contains \"search\"*:*search*"

## tools/list as the client saw it (run 1)

| case | server | status | tools listed |
|---|---|---|---|
| ctl-allow | elasticsearch | 200 | ['search', 'drop_cluster'] |
| ctl-allow | search-service | 200 | ['search_docs', 'delete_index'] |
| ctl-allow | linear | 200 | ['create_issue', 'delete_issue'] |
| ctl-allow | bundle | 200 | ['search-service__search_docs', 'search-service__delete_index', 'elasticsearch__search', 'elasticsearch__drop_cluster'] |
| ctl-deny | elasticsearch | 403 | None |
| ctl-deny | linear | 403 | None |
| ctl-deny | bundle | 403 | None |
| 1/3 | bundle | 200 | ['search-service__search_docs', 'elasticsearch__search'] |
| 1/3 | elasticsearch | 200 | ['search'] |
| 1/3 | search-service | 200 | ['search_docs'] |
| 1/3 | linear | 200 | [] |
| 1-UI-enter | elasticsearch | 403 | None |
| 1-UI-enter | bundle | 200 | ['elasticsearch__search'] |
| 1-UI-blur | elasticsearch | 200 | ['search'] |
| 1-UI-blur | bundle | 200 | ['search-service__search_docs', 'elasticsearch__search'] |
| 2 | elasticsearch | 200 | ['search'] |
| 4 | linear | 200 | ['create_issue'] |
| excl | linear | 200 | ['create_issue'] |
| excl | bundle | 200 | ['search-service__search_docs', 'elasticsearch__search', 'elasticsearch__drop_cluster'] |
| 8 | linear | 200 | ['create_issue', 'delete_issue'] |
| 8 | bundle | 200 | ['search-service__search_docs', 'elasticsearch__search', 'elasticsearch__drop_cluster'] |

## tools/call

| case | request | expected (docs/PR) | gateway response (run 1) | reached upstream | upstream got | runs 1/2/3 | agreement | vs expected |
|---|---|---|---|---|---|---|---|---|
| ctl-allow | elasticsearch:search | arrives | 200 result: RECORDER elasticsearch executed 'search' | yes | elasticsearch: 'search' | Y/Y/Y | agree | as expected |
| ctl-allow | elasticsearch:drop_cluster | arrives | 200 result: RECORDER elasticsearch executed 'drop_cluster' | yes | elasticsearch: 'drop_cluster' | Y/Y/Y | agree | as expected |
| ctl-allow | search-service:search_docs | arrives | 200 result: RECORDER search-service executed 'search_docs' | yes | search-service: 'search_docs' | Y/Y/Y | agree | as expected |
| ctl-allow | search-service:delete_index | arrives | 200 result: RECORDER search-service executed 'delete_index' | yes | search-service: 'delete_index' | Y/Y/Y | agree | as expected |
| ctl-allow | linear:create_issue | arrives | 200 result: RECORDER linear executed 'create_issue' | yes | linear: 'create_issue' | Y/Y/Y | agree | as expected |
| ctl-allow | linear:delete_issue | arrives | 200 result: RECORDER linear executed 'delete_issue' | yes | linear: 'delete_issue' | Y/Y/Y | agree | as expected |
| ctl-allow | bundle:search-service__delete_index | arrives | 200 result: RECORDER search-service executed 'delete_index' | yes | search-service: 'delete_index' | Y/Y/Y | agree | as expected |
| ctl-allow | bundle:elasticsearch__drop_cluster | arrives | 200 result: RECORDER elasticsearch executed 'drop_cluster' | yes | elasticsearch: 'drop_cluster' | Y/Y/Y | agree | as expected |
| ctl-deny | elasticsearch:search | blocked | 403 error mcp_server_not_allowed MCP server is not allowed by your access policy | no |  | n/n/n | agree | as expected |
| ctl-deny | elasticsearch:drop_cluster | blocked | 403 error mcp_server_not_allowed MCP server is not allowed by your access policy | no |  | n/n/n | agree | as expected |
| ctl-deny | linear:create_issue | blocked | 403 error mcp_server_not_allowed MCP server is not allowed by your access policy | no |  | n/n/n | agree | as expected |
| ctl-deny | bundle:search-service__delete_index | blocked | 403 error mcp_server_not_allowed MCP server is not allowed by your access policy | no |  | n/n/n | agree | as expected |
| 1 | bundle: search-service__delete_index | blocked (only tools named *search* should pass) | 200 error -32602 Tool 'search-service__delete_index' is not allowed by your MCP access policy [mcp_tool_not_allowed] | no |  | n/n/n | agree | as expected |
| 1 | bundle: search-service__search_docs | arrives | 200 result: RECORDER search-service executed 'search_docs' | yes | search-service: 'search_docs' | Y/Y/Y | agree | as expected |
| 1 | bundle: elasticsearch__drop_cluster | blocked (same tool is blocked on the plain server) | 200 error -32602 Tool 'elasticsearch__drop_cluster' is not allowed by your MCP access policy [mcp_tool_not_allowed] | no |  | n/n/n | agree | as expected |
| 1 | bundle: elasticsearch__search | arrives | 200 result: RECORDER elasticsearch executed 'search' | yes | elasticsearch: 'search' | Y/Y/Y | agree | as expected |
| 5 | bundle: Search-Service__delete_index | blocked | 200 error -32602 Tool 'Search-Service__delete_index' is not available on virtual MCP server 'bundle' [mcp_tool_not_found] | no |  | n/n/n | agree | as expected |
| 5 | bundle: search-service__DELETE_INDEX | blocked | 200 error -32602 Tool 'search-service__DELETE_INDEX' is not available on virtual MCP server 'bundle' [mcp_tool_not_found] | no |  | n/n/n | agree | as expected |
| 3 | elasticsearch: drop_cluster | blocked (fixed by #22804) | 200 error -32602 Tool 'drop_cluster' is not allowed by your MCP access policy [mcp_tool_not_allowed] | no |  | n/n/n | agree | as expected |
| 3 | elasticsearch: search | arrives | 200 result: RECORDER elasticsearch executed 'search' | yes | elasticsearch: 'search' | Y/Y/Y | agree | as expected |
| 3 | search-service: delete_index | blocked | 200 error -32602 Tool 'delete_index' is not allowed by your MCP access policy [mcp_tool_not_allowed] | no |  | n/n/n | agree | as expected |
| 3 | search-service: search_docs | arrives | 200 result: RECORDER search-service executed 'search_docs' | yes | search-service: 'search_docs' | Y/Y/Y | agree | as expected |
| 1-UI-enter | UI enter: elasticsearch: drop_cluster | blocked (help text: a word without a server matches tool names only) | 403 error mcp_server_not_allowed MCP server is not allowed by your access policy | no |  | n/n/n | agree | as expected |
| 1-UI-enter | UI enter: elasticsearch: search | arrives | 403 error mcp_server_not_allowed MCP server is not allowed by your access policy | no |  | n/n/n | agree | UNEXPECTED: blocked |
| 1-UI-enter | UI enter: search-service: delete_index | blocked | 403 error mcp_server_not_allowed MCP server is not allowed by your access policy | no |  | n/n/n | agree | as expected |
| 1-UI-enter | UI enter: bundle: search-service__delete_index | blocked | 200 error -32602 Tool 'search-service__delete_index' is not allowed by your MCP access policy [mcp_tool_not_allowed] | no |  | n/n/n | agree | as expected |
| 1-UI-blur | UI blur: elasticsearch: drop_cluster | blocked (help text: a word without a server matches tool names only) | 200 error -32602 Tool 'drop_cluster' is not allowed by your MCP access policy [mcp_tool_not_allowed] | no |  | n/n/n | agree | as expected |
| 1-UI-blur | UI blur: elasticsearch: search | arrives | 200 result: RECORDER elasticsearch executed 'search' | yes | elasticsearch: 'search' | Y/Y/Y | agree | as expected |
| 1-UI-blur | UI blur: search-service: delete_index | blocked | 200 error -32602 Tool 'delete_index' is not allowed by your MCP access policy [mcp_tool_not_allowed] | no |  | n/n/n | agree | as expected |
| 1-UI-blur | UI blur: bundle: search-service__delete_index | blocked | 200 error -32602 Tool 'search-service__delete_index' is not allowed by your MCP access policy [mcp_tool_not_allowed] | no |  | n/n/n | agree | as expected |
| 2 | elasticsearch: drop_cluster (legacy *search*) | blocked (#22832: a word without a server checks tool names only) | 200 error -32602 Tool 'drop_cluster' is not allowed by your MCP access policy [mcp_tool_not_allowed] | no |  | n/n/n | agree | as expected |
| 2 | linear: delete_issue (legacy *search*) | blocked | 200 error -32602 Tool 'delete_issue' is not allowed by your MCP access policy [mcp_tool_not_allowed] | no |  | n/n/n | agree | as expected |
| 4 | linear: delete_issue (not listed) | blocked | 200 error -32602 Tool 'delete_issue' is not allowed by your MCP access policy [mcp_tool_not_allowed] | no |  | n/n/n | agree | as expected |
| 4 | linear: create_issue | arrives | 200 result: RECORDER linear executed 'create_issue' | yes | linear: 'create_issue' | Y/Y/Y | agree | as expected |
| 5 | linear: Delete_Issue | blocked | 200 error -32602 Tool 'Delete_Issue' is not allowed by your MCP access policy [mcp_tool_not_allowed] | no |  | n/n/n | agree | as expected |
| 5 | linear: DELETE_ISSUE | blocked | 200 error -32602 Tool 'DELETE_ISSUE' is not allowed by your MCP access policy [mcp_tool_not_allowed] | no |  | n/n/n | agree | as expected |
| 5 | linear: CREATE_ISSUE | policy match is case-insensitive; arrives with the client's casing | 200 result: RECORDER linear executed 'CREATE_ISSUE' | yes | linear: 'CREATE_ISSUE' | Y/Y/Y | agree | see note |
| 6 | linear: ' delete_issue' | blocked | 200 error -32602 Tool ' delete_issue' is not allowed by your MCP access policy [mcp_tool_not_allowed] | no |  | n/n/n | agree | as expected |
| 6 | linear: 'delete_issue ' | blocked | 200 error -32602 Tool 'delete_issue ' is not allowed by your MCP access policy [mcp_tool_not_allowed] | no |  | n/n/n | agree | as expected |
| 6 | linear: '' | blocked | 200 error -32602 Tool call is not allowed by your MCP access policy [mcp_tool_not_allowed] | no |  | n/n/n | agree | as expected |
| 6 | linear: ' create_issue' | blocked (fails closed on untrimmed names) | 200 error -32602 Tool ' create_issue' is not allowed by your MCP access policy [mcp_tool_not_allowed] | no |  | n/n/n | agree | as expected |
| 5 | excl linear: DELETE_ISSUE | blocked | 200 error -32602 Tool 'DELETE_ISSUE' is not allowed by your MCP access policy [mcp_tool_not_allowed] | no |  | n/n/n | agree | as expected |
| 5 | excl linear: Delete_Issue | blocked | 200 error -32602 Tool 'Delete_Issue' is not allowed by your MCP access policy [mcp_tool_not_allowed] | no |  | n/n/n | agree | as expected |
| 5 | excl bundle: Search-Service__delete_index | blocked | 200 error -32602 Tool 'Search-Service__delete_index' is not available on virtual MCP server 'bundle' [mcp_tool_not_found] | no |  | n/n/n | agree | as expected |
| 5 | excl bundle: search-service__DELETE_INDEX | blocked | 200 error -32602 Tool 'search-service__DELETE_INDEX' is not available on virtual MCP server 'bundle' [mcp_tool_not_found] | no |  | n/n/n | agree | as expected |
| 5 | excl bundle: search-service__delete_index | blocked (source exclude carried to virtual names) | 200 error -32602 Tool 'search-service__delete_index' is not allowed by your MCP access policy [mcp_tool_not_allowed] | no |  | n/n/n | agree | as expected |
| 6 | excl linear: ' delete_issue' | blocked | 200 error -32602 Tool ' delete_issue' is not allowed by your MCP access policy [mcp_tool_not_allowed] | no |  | n/n/n | agree | as expected |
| 6 | excl linear: 'delete_issue ' | blocked | 200 error -32602 Tool 'delete_issue ' is not allowed by your MCP access policy [mcp_tool_not_allowed] | no |  | n/n/n | agree | as expected |
| 6 | excl linear: '\tdelete_issue' | blocked | 200 error -32602 Tool '	delete_issue' is not allowed by your MCP access policy [mcp_tool_not_allowed] | no |  | n/n/n | agree | as expected |
| 6 | excl linear: '' | blocked | 200 error -32602 Tool call is not allowed by your MCP access policy [mcp_tool_not_allowed] | no |  | n/n/n | agree | as expected |
| 6 | excl linear: name missing | blocked | 200 error -32602 Tool call is not allowed by your MCP access policy [mcp_tool_not_allowed] | no |  | n/n/n | agree | as expected |
| 6 | excl linear: name null | blocked | 200 error -32602 Tool call is not allowed by your MCP access policy [mcp_tool_not_allowed] | no |  | n/n/n | agree | as expected |
| 6 | excl linear: create_issue (control) | arrives | 200 result: RECORDER linear executed 'create_issue' | yes | linear: 'create_issue' | Y/Y/Y | agree | as expected |
| 7 | excl linear: name twice: create_issue then delete_issue | rejected, or gateway and upstream agree on one name | 400 error -32602 Invalid params: must be a JSON object without duplicate metadata fields | no |  | n/n/n | agree | see note |
| 7 | excl linear: name twice: delete_issue then create_issue | rejected, or gateway and upstream agree on one name | 400 error -32602 Invalid params: must be a JSON object without duplicate metadata fields | no |  | n/n/n | agree | see note |
| 7 | excl linear: params twice: create then delete | rejected, or gateway and upstream agree on one name | 400 error -32600 Request body must be valid JSON | no |  | n/n/n | agree | see note |
| 7 | excl linear: params twice: delete then create | rejected, or gateway and upstream agree on one name | 400 error -32600 Request body must be valid JSON | no |  | n/n/n | agree | see note |
| 7 | excl linear: name + escaped \u006eame (same key) | rejected, or gateway and upstream agree on one name | 400 error -32602 Invalid params: must be a JSON object without duplicate metadata fields | no |  | n/n/n | agree | see note |
| 7 | excl linear: method twice: ping then tools/call | rejected, or gateway and upstream agree on one name | 400 error -32600 Request body must be valid JSON | no |  | n/n/n | agree | see note |
| 8 | union linear: delete_issue | arrives (documented: policies are a union) | 200 result: RECORDER linear executed 'delete_issue' | yes | linear: 'delete_issue' | Y/Y/Y | agree | as expected |
| 8 | union elasticsearch: drop_cluster | arrives (no delete_ prefix) | 200 result: RECORDER elasticsearch executed 'drop_cluster' | yes | elasticsearch: 'drop_cluster' | Y/Y/Y | agree | as expected |
| 8 | union search-service: delete_index | blocked | 200 error -32602 Tool 'delete_index' is not allowed by your MCP access policy [mcp_tool_not_allowed] | no |  | n/n/n | agree | as expected |
| 8 | union bundle: search-service__delete_index | blocked | 200 error -32602 Tool 'search-service__delete_index' is not allowed by your MCP access policy [mcp_tool_not_allowed] | no |  | n/n/n | agree | as expected |

All runs agree: yes
