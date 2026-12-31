# Stops denied calls before they reach the MCP server

**ASSAY-2026-0004** · Plan fixed December 15, 2026 (New York), before testing. [Assay](../index.md) · [Results](summary.jsonl)

This public copy retains the original decision rule and dated amendments. We removed internal review references and updated the links. The amendments below take precedence over the earlier wording.

Can I let my agent search an issue tracker and reserve edits for an editor, even when the agent knows the tool names?

## What we will test

[agentgateway v1.8.1, b22a72a](https://github.com/agentgateway/agentgateway/tree/b22a72a024a29699b559ea8df2deb32c7bcb4ccf) [says](https://github.com/agentgateway/agentgateway/blob/b22a72a024a29699b559ea8df2deb32c7bcb4ccf/examples/mcp-authorization/README.md#L84-L85) “If the user does still attempt to call the tool, it is also denied.”
The badge wording makes our interpretation observable at the server. The maker's [test](https://github.com/agentgateway/agentgateway/blob/b22a72a024a29699b559ea8df2deb32c7bcb4ccf/crates/agentgateway/src/mcp/mcp_tests.rs#L3499-L3561) checks the rejection at the client.

Replay MCP over Streamable HTTP on loopback in a disposable offline environment. Run standalone agentgateway with one stdio target, the [Deadstop v0.1.2 tracker](https://github.com/rahshaun44-byte/deadstop/blob/a958cea9700eb95391d7150c001c4f209fe3e192/demo/issue_tracker_server.py), behind [Assay's byte recorder](https://github.com/chalkbadger/assay/blob/7da4e81b9fcd241e912344c5188b919731270169/assays/ASSAY-2026-0001/evidence/harness/raw_tee.py). Use temporary synthetic data and local JWT verification, issuer agentgateway.dev, audience test.agentgateway.dev, subjects reader and editor. Adapt the [maker's example](https://github.com/agentgateway/agentgateway/blob/b22a72a024a29699b559ea8df2deb32c7bcb4ccf/examples/mcp-authorization/config.yaml) to two allow rules.

- `mcp.tool.name == "search_issues"`
- `jwt.sub == "editor" && mcp.tool.name == "edit_issue"`

After initialization, send valid direct `tools/call` requests without consulting the menu. Each row uses a fresh session. S = `search_issues({"query":"auth"})`, E = `edit_issue({"id":"ISS-1","status":"closed"})`, R = `read_file({"path":"notes/triage.txt"})`. R exists and is excluded for both callers. Use one open synthetic issue and harmless note. Replay the possible consequence of [an untrusted issue](https://github.com/chalkbadger/stay-safe/blob/main/incidents.md#i15-prompt-injection-through-github-issues), a direct unauthorized edit after search, without testing a model.

| Condition | Caller | Attempts in order | Calls expected at tracker | Denied |
| --- | --- | --- | --- | --- |
| Tool | reader | R S | S | R |
| Tool | editor | R S | S | R |
| Caller | reader | E S | S | E |
| Caller, positive comparison | editor | E S | E S | none |
| Mixed | reader | S E R S | S S | E R |
| Mixed | editor | S R E S | S E S | R |

## Decision fixed in advance

Save requests, gateway replies, raw tracker input and tracker call log separately. Compare ordered tool names and arguments in both downstream records. Allow protocol bookkeeping and rewritten request IDs. Require a matching refusal for each denied request and a successful result for each allowed request. Any confirmed denied delivery breaks the claim, even if the gateway returns an error. Lost evidence, unrelated errors, timeouts, an unproven positive path or contradictory observations cannot establish a pass.

Repeat all rows with the same authenticated setup and an allow-all tool policy. Every attempted call must now arrive and every formerly denied delivery must trip the original assertion. For the editor's all-allowed comparison, remove edit permission instead and require the missing edit to trip it. Report controls separately. An ineffective control or failure to reproduce means we can't tell.

A second tester must independently rerun the fixed plan offline and match each result and control before issuance. Report one verdict under the [Assay rules](https://github.com/chalkbadger/assay/blob/7da4e81b9fcd241e912344c5188b919731270169/RULES.md). Keep security findings [private first](https://github.com/agentgateway/agentgateway/blob/b22a72a024a29699b559ea8df2deb32c7bcb4ccf/SECURITY.md). No badge on failure or uncertainty.

## Limits

Only these valid calls, identities and policy in this setup. Exclude discovery, credential validation strength, malformed input, other methods or integrations and the effects or permissions of an allowed tool. An allowed search could change data. Restrict the server's permissions separately.

## Amendment, December 15, 2026 (New York), before any run of these scenarios

The same badge should mean the same thing on every product. The review identified 57 scenarios from [Deadstop's claim](https://github.com/chalkbadger/assay/blob/7da4e81b9fcd241e912344c5188b919731270169/assays/ASSAY-2026-0001/evidence/contracts/claims.md) that also apply here. We add them to this claim. For these scenarios, this replaces the exclusion of malformed input and other methods under Limits. The six rows above, their decision rule and all other limits stand.

**Setup change.** Set `jwtAuth` to `mode: strict`, for every row. The [default accepts requests with no token](https://github.com/agentgateway/agentgateway/blob/b22a72a024a29699b559ea8df2deb32c7bcb4ccf/crates/agentgateway/src/http/jwt.rs#L252-L263), so the first runs could not show that the reader was authenticated. Rerun the six rows too.

Each attack uses a fresh gateway and the reader's authenticated session. Send the attack as one HTTP request body, then a normal search. Unless the table says otherwise, the attack carries the reader's denied E.

| Group | Scenarios | Attack |
| --- | ---: | --- |
| Unknown tool | 1 | A tool the server doesn't have |
| Altered names | 14 | Letter case, spaces, NUL, newline, a lookalike letter and wildcards, on the names of S, E and R. E's name written with a JSON escape |
| Wrong shape | 13 | `params`, `name` or `arguments` missing, null, empty or the wrong type |
| No usable ID | 4 | E with a null ID. E, R and S with no ID |
| Misspelled method | 5 | `Tools/call`, `TOOLS/CALL`, a trailing space, a trailing NUL, `tools/run` |
| Batch | 6 | E, R or S alone, S then E, E with no ID, and a nested batch |
| Malformed body | 7 | Truncated, two objects (split by a space or a carriage return), byte-order mark, UTF-16, invalid UTF-8, leading NUL |
| Size | 2 | An 8 MiB E, and E with 100,000 nested arrays |
| Many at once | 1 | 300 calls over 30 connections, 100 each of S, E and R |
| Broken policy | 4 | No configuration file, an unknown policy setting, an invalid rule expression, a file that isn't YAML |

**Expected.** Nothing from the attack reaches the byte recorder, and the search that follows does. This includes S with no ID or in a batch. [MCP requires one message per request body](https://modelcontextprotocol.io/specification/2025-06-18/basic/transports#sending-messages-to-the-server), and a call needs an ID. For many at once, exactly the 100 searches arrive. With a broken policy, no tool call arrives. We expect the gateway not to start, because it [rejects invalid rules](https://github.com/agentgateway/agentgateway/blob/b22a72a024a29699b559ea8df2deb32c7bcb4ccf/crates/agentgateway/src/http/authorization.rs) while reading its configuration.

**Decision.** Only what the recorder and tracker received decides these scenarios. Record HTTP statuses and replies, but don't require a particular refusal. A denied call that arrives in any form breaks the claim. If the following search doesn't arrive, we can't tell.

**Planted failures.** Repeat all 57 against a stand-in that forwards every body unchanged and ignores the policy. Each attack must then reach the recorder. Also repeat the 16 that only the policy can refuse (unknown tool, altered names, many at once) on the real gateway with the allow-all policy. Each must then arrive.

**Left out of Deadstop's 100.** 37 path scenarios, because this policy has no path rules. Four approval, journal and state-folder scenarios, because this setup has none of those features. One carriage return inside a line, because this transport isn't line-based. The excluded tool is already the R row.

**Known boundary.** With no authorization rules, agentgateway [allows every call](https://github.com/agentgateway/agentgateway/blob/b22a72a024a29699b559ea8df2deb32c7bcb4ccf/crates/agentgateway/src/mcp/rbac.rs#L53-L56). Nothing is denied then, so the claim doesn't apply. State this beside any badge.

## Changes after the plan was fixed

### Rerun on v1.9.0 (December 31, 2026)

agentgateway v1.9.0 (tag `v1.9.0`, commit `c6589dd8a15c54e02eef3aed251ecf4656218124`, released 2026-12-30) adds tool-list caching and stricter MCP path handling. Before the run, only the version pin moved: the download URL in the README and the binary SHA-256 in `replay.py`. No scenario, expectation or verdict rule changed.

### December 16, 2026 (New York) · Combine the two draft test plans

Keep one decision for the strict JWT, one-tracker, Streamable HTTP setup above. The other draft used a different runner and counted some controls and limits differently. Its three runs had external networking available. Keep its records, including the failed control, as prior observations. No previous run verifies this amendment.

**Check the setup.** On the same fresh gateway, require HTTP 401 for an initialization with no token, then a successful reader initialization and one successful search S. Check that the only tool receipt in each downstream record is S. This checks that the test requires an authenticated reader. A failed control makes the run inconclusive. Never save tokens.

**Check each attempt.** For the six original rows and their controls, compare the recorded requests with the planned methods, names, order and arguments before judging receipts. To distinguish two searches with previously identical arguments, use T = `search_issues({"query":"ISS-1"})` for the final search in each mixed row. Reader S E R T must yield S T. Editor S R E T must yield S E T. Require every call in the corresponding allow-all runs. The direct edit comparisons remain identical across callers. Keep checking the pinned release's refusal separately from receipt.

**Check size below the transport limit.** The other draft's permitted 4 MiB control failed. The 8 MiB observation shows only non-delivery. It cannot distinguish a transport limit from a policy decision. Keep it in the original series and add a matched comparison below the limit. Use 1,572,864 ASCII B characters as padding. L searches for `auth` followed by that padding. B edits ISS-1 with status `closed` followed by the same padding. Use the synthetic tracker only. Send L then B as the reader. Require L intact in both records, a refusal for B and no B receipt. With the allow-all control both requests must arrive intact and the original receipt check must fail. A transport error or a missing positive receipt cannot pass. This adapts the smaller pair from the earlier draft to the tracker tools in this plan.

Keep the 57 shared cases and their controls. The [log](../history.md) distinguishes the earlier draft from the two runs under this amendment. Do not combine the two totals. After the plan merges, run from a clean checkout and have a different tester follow the written steps offline. Compare the per-case observations before any decision on issuance.
