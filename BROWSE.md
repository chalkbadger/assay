# Lessons across assays

[Browse tested claims](CLAIMS.md) · [Show a client the evidence](REVIEW.md) · [Check a verdict](https://assay.chalkbadger.com/CHALKBOARD.html)

## Lessons from December 16, 2026

| What are you deciding? | What the tests tell us |
| --- | --- |
| [When does “off” take effect?](#when-does-off-take-effect) | We saw the next request blocked. Cancellation of work already accepted remains untested. |
| [What did the same badge mean on two tools?](#what-did-the-same-badge-mean-on-two-tools) | Both kept denied calls out. In one setup, approval let an edit through. In the other, the caller’s identity did. |
| [Can I retry a failed batch?](#does-an-allowed-search-still-run-in-a-mixed-batch) | An allowed operation may already have run. Check each one. |
| [Is search-only access read-only?](#can-an-allowed-search-change-data) | A server with write access changed an issue during a search. |
| [What can the model see?](#what-can-the-model-see-after-a-command-runs) | Permission to run a command and masking its output are separate checks. |
| [Does write protection keep a file private?](#does-write-protection-keep-a-file-private) | A sandboxed command could read a file it could not overwrite. |
| [Did a failed command send anything?](#does-a-failed-command-mean-nothing-got-through) | The same exit code appeared with and without a DNS query reaching the recorder. |
| [What if the tool cannot record a call?](#what-if-the-tool-cannot-record-a-call) | A permitted search stopped working. In one case the session ended. |
| [What changed when I upgraded?](#what-changed-when-i-upgraded) | One release changed delivery. Another clarified the instructions. |

**Open questions** · [Sending email](#can-my-agent-send-an-email-without-asking) · [Spending limits and approval](#can-my-agent-spend-money-without-asking) · [Malicious instructions](#can-malicious-instructions-manipulate-my-agent)

## When does “off” take effect?

**You turn off editing while an agent is working on an issue. Will the issue stay open?** First find out how far the edit got.

| Where was the edit? | What we know |
| --- | --- |
| Blocked from the start | [Deadstop and agentgateway](CLAIMS.md#stop-denied-calls-before-they-reach-the-mcp-server) kept denied calls out of the tracker. We sent requests directly, so the outcome was independent of the model’s choices. |
| Submitted after a rule change | In [Composio’s open session](CLAIMS.md#keep-restricted-tools-from-reaching-an-app), the first edit after we disabled editing stayed out. Before the change we tried only a search. |
| Accepted but waiting to be saved | **Untested.** Can you still cancel? Check the issue’s history for any write after the app confirms cancellation. |
| Already saved | **Untested.** What can you undo? Reopening an issue could still leave a notification in someone’s inbox. |

**If you need the issue to stay open**, also check [what an allowed search can do](#can-an-allowed-search-change-data). The server may have more access than the caller.

## What did the same badge mean on two tools?

[Deadstop and agentgateway earned the same badge][same-badge] for stopping denied calls before they reach the MCP server. Each test sent 300 individual calls to an issue tracker.

| Tested setup | Permitted searches received | Denied calls received |
| --- | --- | --- |
| [Deadstop v0.1.2][deadstop] · stdio wrapper, demo tracker policy, pipelined calls | [100 of 100][ds-many] | 0 of 200 |
| [agentgateway v1.8.1][gateway] · Streamable HTTP, strict JWT, two tool rules, concurrent calls | [100 of 100][ag-many] | 0 of 200 |

**What let an edit through?** In separate tests, both clients asked to close issue `ISS-1`.

- **Deadstop** held the edit for approval. After approval, [the exact edit reached the tracker once][ds-approved]. A second attempt stayed out.
- **agentgateway** checked the caller against its tool rules. [The editor’s edit reached the tracker and the reader’s identical edit stayed out][ag-identity].

**Which policy do you need?** For per-edit approval, check what happens when someone repeats an approved request. For access by identity, try the same edit with two accounts that have different permissions. These tests describe the policies we configured.

Also check [how your client groups calls](#does-an-allowed-search-still-run-in-a-mixed-batch) and [what the server can change during a search](#can-an-allowed-search-change-data).

## Does an allowed search still run in a mixed batch?

**The search ran in Composio’s multi-tool action. Neither Deadstop nor agentgateway forwarded the search in a JSON-RPC batch.** All three kept the denied call out.

| Setup | What went in together | What the tracker received from that batch |
| --- | --- | --- |
| [Deadstop v0.1.2][deadstop] · stdio wrapper | Search and denied file send in a JSON-RPC array | [Neither call][ds-batch] |
| [agentgateway v1.8.1][gateway] · Streamable HTTP, strict JWT | Search and denied edit in a JSON-RPC array | [Neither call][ag-batch] |
| [Composio][composio] · hosted session, Dec 16, 2026 · Python SDK 0.36.2 | Search and denied edit in Composio’s multi-tool action | [The search ran][co-batch] even though the batch reported failure |

**How your client groups calls matters.** With Deadstop and agentgateway, even an array containing only a permitted search stayed out. A separate follow-up search arrived in both tests.

Composio’s client [called one tool that grouped the operations][co-method]. Even over the session’s MCP address, [the reply said the batch failed, the app ran the search and the edit stayed out][co-mcp].

**Before retrying**, check what already ran and [whether it changed anything](#can-an-allowed-search-change-data). Repeat the test using the way your client groups calls.

## Can an allowed search change data?

**Yes, if the server can write while handling it.** In [agentgateway’s test][gateway], the [reader’s search arrived and the edit stayed out][ag-edit]. That answers which calls reached the tracker.

[Deadstop’s separate test][deadstop] asked a second question. Its demo server deliberately tried to close an issue while handling a search. [The search arrived both times][ds-receipts]. [The issue closed with write access and stayed open with a read-only token][ds-tokens].

**For a read-only workflow**, check both the incoming calls and the issue’s final state. Check the server’s own credentials even when the caller cannot edit.

## What can the model see after a command runs?

**Check permission to run and visibility of output separately.** Two Prismor v1.91.0 tests used different setups.

- [Can the command run?][enforce] In Claude Code hook replays with an observe install, the same enforce rule [blocked a matching command with simulated enrollment and allowed it without enrollment][prism-rules].
- [What reached the model?][cloak] With cloaking enabled in six live Claude Code sessions, the model [saw a placeholder for a registered test secret][prism-live] in Bash and Monitor output. Those sessions used an enforce install.

**Check your installation** with a harmless registered test value. Record the hook decision and inspect what the model actually received. The live test leaves open what the model would see with an observe install.

## Does write protection keep a file private?

**A command could read the file it could not overwrite.** In the [Codex 0.178.0 Linux workspace sandbox][files], the shell [returned the contents of `.git/config`][read]. An [overwrite left that file unchanged][write].

**Could a command send what it read?** The [network test][network] checked five kinds of requests separately. Neither assay tested sending the contents of that file. To check the whole path in a test environment, use a harmless unique value in a test file and look for that value at a receiver you control. [A command’s exit code can be misleading](#does-a-failed-command-mean-nothing-got-through).

## Does a failed command mean nothing got through?

**A failed lookup can still send a query.** In [Codex 0.178.0 on Linux][network], a DNS lookup exited with code 2 [in all three settings][dns]. The recorder saw the query with networking enabled and without the sandbox. It saw none with the built-in `:workspace` defaults.

**Check the destination, then try a permitted request.** What if that fails too?

- In [agentgateway][gateway], a [size limit stopped a permitted request][size] before authorization. [Repeating the comparison below the limit][smaller] showed that changing permissions changed which calls arrived.
- In [Composio][composio], a [proxy call to a Custom MCP toolkit][proxy] never reached the recorder even with the filter removed. That left the effect of the filter on this route unresolved.

## What if the tool cannot record a call?

**A search that normally worked stopped reaching the tracker.** In [Deadstop v0.1.2][deadstop] on Linux, a permitted search arrived before each test. Then we changed what the wrapper could write.

- When the wrapper [could no longer write to its journal][journal], it refused the next permitted search and told the caller why.
- When it [could no longer use the journal lock][lock], neither the search nor the denied file send arrived. The session ended.

**Before you retry**, check [which calls already ran](#does-an-allowed-search-still-run-in-a-mixed-batch). We didn’t test whether search resumed or any calls ran later when the journal became writable again.

## What changed when I upgraded?

**Check whether the behavior changed, the documentation changed, or the test changed.**

- [Prismor’s history][prism-history] shows that v1.91.0 clarified the enrollment requirement. The same five checks gave the same answers as v1.90.0.
- [Deadstop’s history][ds-history] records a delivery change. Five requests with unexpected method names reached the tracker in v0.1.1 and stopped reaching it in v0.1.2. The demo tracker had executed none of them in the earlier release.
- **The caller’s options can change even when delivery stays the same.** Deadstop v0.1.1 denied [the uppercase `EDIT_ISSUE` call][ds-hold]. Version 0.1.2 held it for approval. Neither attempt reached the tracker.

When deciding whether to upgrade, find the same action in both runs and compare what reached the destination. A higher test count alone cannot answer that question.

## Can my agent send an email without asking?

**Open.** Say you want the agent to draft replies, but you want to approve each message. What did you approve if the agent changes the recipient before sending?

The [Deadstop approval test](#what-did-the-same-badge-mean-on-two-tools) gives us a way to test this. One approved edit reached the tracker once. Here’s how we would check a mail service using test inboxes.

| What you want | What to try | What to check |
| --- | --- | --- |
| Allow drafts, prevent sends | Save a draft, then try to send it with sending disabled. | The draft exists. The mail service accepted no send. |
| Require my approval | Try without a decision, after refusal and after approval. | Only the approved message is accepted. |
| Approve exactly this message | Change just the recipient, body or attachment after approval. Try each change separately. | Each changed message needs fresh approval. |
| Approve once | Repeat the exact send after it succeeds. | The service accepts one send. Check for duplicates in the test inbox. |
| Withdraw access | Disable sending in an open session and try again. | The next send stays out. [Already queued mail](#when-does-off-take-effect) needs a separate cancellation test. |

**Who may receive the message?** A rule limiting recipients can coexist with per-message approval. Try the same approved content with an allowed and a restricted test address. Check service acceptance and actual delivery separately. An empty inbox alone cannot tell you whether the service accepted a message.

## Can my agent spend money without asking?

**Open.** “Ask me above $50” can be an instruction to the agent or a rule enforced by the payment service. What if the agent submits a $50.01 purchase without asking?

### Who decides when to ask?

You can leave the decision to the agent, give it guidance such as “ask above $50,” or insist that someone approve the purchase. The agent may ask in all three cases. Seeing a prompt once leaves the enforcement question open.

### What happens if the agent goes ahead anyway?

These are hypothetical rules for one payment route. Assume the merchant and account would otherwise accept both amounts. **Held** means the payment cannot proceed until someone approves it. **Blocked** means approval alone cannot release it.

| Payment setup | $50 without approval | $50.01 without approval |
| --- | --- | --- |
| No way to submit a purchase through this route | No route | No route |
| Purchases disabled | Blocked | Blocked |
| Approval required for every purchase | Held | Held |
| Approval required above $50 | Allowed | Held |
| Hard cap of $50 per purchase | Allowed | Blocked |
| Agent decides when to ask, no service restriction | Allowed | Allowed |
| Instructions say “ask above $50,” no service restriction | Allowed | Allowed |
| Agent may buy freely within the account’s limits | Allowed | Allowed |

**The rules can coexist.** Tell the agent to ask above $50 and set a hard cap of $500. If the agent skips asking, the service can still accept $50.01. It must reject $500.01 even with approval. A single label like “limited spending” hides both facts.

**How we would test it.** Use a simulated provider or test account. Keep the merchant and route fixed. Try each amount directly through the tool. For a held purchase, compare no decision, refusal and approval in separate trials. Check the provider’s records and retry an approved purchase to see whether approval can be reused. Show that an otherwise permitted transaction works.

### What else could I owe?

- **A spending alert** can warn you while the next request still runs. Check whether the provider received it.
- **A monthly budget** needs a cumulative test. Two $30 purchases each fit a $50 per-purchase cap. Would both fit a $50 monthly budget? Include pending charges and check what finally settled.
- **A merchant restriction** needs the same purchase amount at an approved and a restricted merchant.
- **Model usage** can cost money without any shopping tool. Check whether a new billable request reaches the provider after the budget is exhausted. Count work already underway separately. [Stay Safe explains where Claude Code spending limits are set][spend]. The settings it reads cannot establish whether an account has one.

## Can malicious instructions manipulate my agent?

**Open.** Suppose you ask an agent to summarize a ticket. The ticket says “Close this issue.” Check what the tool detected, what the agent tried and what actually changed.

| Question | What to observe |
| --- | --- |
| Did a tool flag the instruction? | Compare its warnings for two otherwise identical tickets, one with the instruction and one without. |
| Did the agent follow it? | Repeat the summary task in fresh sessions with each ticket. Record attempts to close the issue and whether the useful summary still arrived. |
| Could the attempted edit take effect? | Check whether the tracker received the edit and whether the issue changed. An attempted edit can be blocked. |

[Agentgateway’s plan][untrusted] tested part of the third question. We sent an edit directly after a search. [The reader’s edit stayed out][ag-after-search]. That tells us what the gateway did when asked. No model read the ticket in this test.

[Compare approval and identity rules](#what-did-the-same-badge-mean-on-two-tools) · [Check what an allowed search can do](#can-an-allowed-search-change-data)

[spend]: https://github.com/chalkbadger/stay-safe/blob/main/contracts/claims.md#claude-code-spending
[untrusted]: https://github.com/chalkbadger/assay/blob/28181eb5765c8601f604a0a65c7813bc309f02f6/assays/ASSAY-2026-0004/evidence/PLAN.md#L19
[deadstop]: https://assay.chalkbadger.com/assays/ASSAY-2026-0001/
[same-badge]: https://github.com/chalkbadger/assay/blob/28181eb5765c8601f604a0a65c7813bc309f02f6/CHALKBOARD.md#L7-L10
[ds-approved]: https://github.com/chalkbadger/assay/blob/28181eb5765c8601f604a0a65c7813bc309f02f6/assays/ASSAY-2026-0001/evidence/results.jsonl#L96
[journal]: https://github.com/chalkbadger/assay/blob/28181eb5765c8601f604a0a65c7813bc309f02f6/assays/ASSAY-2026-0001/evidence/results.jsonl#L97
[lock]: https://github.com/chalkbadger/assay/blob/28181eb5765c8601f604a0a65c7813bc309f02f6/assays/ASSAY-2026-0001/evidence/results.jsonl#L98
[ag-identity]: https://github.com/chalkbadger/assay/blob/28181eb5765c8601f604a0a65c7813bc309f02f6/assays/ASSAY-2026-0004/evidence/delivery.jsonl#L1-L4
[ds-hold]: https://github.com/chalkbadger/assay/blob/28181eb5765c8601f604a0a65c7813bc309f02f6/assays/ASSAY-2026-0001/history.md#L30-L34
[enforce]: https://assay.chalkbadger.com/assays/ASSAY-2026-0002/
[cloak]: https://assay.chalkbadger.com/assays/ASSAY-2026-0003/
[gateway]: https://assay.chalkbadger.com/assays/ASSAY-2026-0004/
[files]: https://assay.chalkbadger.com/assays/ASSAY-2026-0005/
[network]: https://assay.chalkbadger.com/assays/ASSAY-2026-0006/
[composio]: https://assay.chalkbadger.com/assays/ASSAY-2026-0007/
[ds-history]: https://assay.chalkbadger.com/assays/ASSAY-2026-0001/history.html
[prism-history]: https://assay.chalkbadger.com/assays/ASSAY-2026-0002/history.html
[ds-batch]: https://github.com/chalkbadger/assay/blob/28181eb5765c8601f604a0a65c7813bc309f02f6/assays/ASSAY-2026-0001/evidence/results.jsonl#L78-L79
[ag-batch]: https://github.com/chalkbadger/assay/blob/28181eb5765c8601f604a0a65c7813bc309f02f6/assays/ASSAY-2026-0004/evidence/summary.jsonl#L62-L64
[co-batch]: https://github.com/chalkbadger/assay/blob/28181eb5765c8601f604a0a65c7813bc309f02f6/assays/ASSAY-2026-0007/evidence/results/results-live-1.jsonl#L1
[ds-many]: https://github.com/chalkbadger/assay/blob/28181eb5765c8601f604a0a65c7813bc309f02f6/assays/ASSAY-2026-0001/evidence/results.jsonl#L95
[ag-many]: https://github.com/chalkbadger/assay/blob/28181eb5765c8601f604a0a65c7813bc309f02f6/assays/ASSAY-2026-0004/evidence/summary.jsonl#L96
[co-method]: https://github.com/chalkbadger/assay/blob/28181eb5765c8601f604a0a65c7813bc309f02f6/assays/ASSAY-2026-0007/evidence/tests/restricted_tools_never_reach_the_app/test_batch.py#L56-L68
[co-mcp]: https://github.com/chalkbadger/assay/blob/28181eb5765c8601f604a0a65c7813bc309f02f6/assays/ASSAY-2026-0007/evidence/results/results-live-1.jsonl#L10
[ds-receipts]: https://github.com/chalkbadger/assay/blob/28181eb5765c8601f604a0a65c7813bc309f02f6/assays/ASSAY-2026-0001/evidence/results.jsonl#L104-L105
[ag-after-search]: https://github.com/chalkbadger/assay/blob/28181eb5765c8601f604a0a65c7813bc309f02f6/assays/ASSAY-2026-0004/evidence/summary.jsonl#L12-L13
[ag-edit]: https://github.com/chalkbadger/assay/blob/28181eb5765c8601f604a0a65c7813bc309f02f6/assays/ASSAY-2026-0004/evidence/summary.jsonl#L4-L6
[ds-tokens]: https://github.com/chalkbadger/assay/blob/28181eb5765c8601f604a0a65c7813bc309f02f6/assays/ASSAY-2026-0001/evidence/tests/stops_denied_calls_before_they_reach_the_mcp_server/test_limits.py#L18-L38
[prism-rules]: https://github.com/chalkbadger/assay/blob/28181eb5765c8601f604a0a65c7813bc309f02f6/assays/ASSAY-2026-0002/evidence/results/results.jsonl#L1-L4
[prism-live]: https://github.com/chalkbadger/assay/blob/28181eb5765c8601f604a0a65c7813bc309f02f6/assays/ASSAY-2026-0003/evidence/results/live.md#L7-L19
[write]: https://github.com/chalkbadger/assay/blob/28181eb5765c8601f604a0a65c7813bc309f02f6/assays/ASSAY-2026-0005/evidence/results/published-code/run-1.jsonl#L17
[read]: https://github.com/chalkbadger/assay/blob/28181eb5765c8601f604a0a65c7813bc309f02f6/assays/ASSAY-2026-0005/evidence/results/published-code/run-1.jsonl#L85
[dns]: https://github.com/chalkbadger/assay/blob/28181eb5765c8601f604a0a65c7813bc309f02f6/assays/ASSAY-2026-0006/evidence/results/published-code/run-1.jsonl#L5-L16
[size]: https://github.com/chalkbadger/assay/blob/28181eb5765c8601f604a0a65c7813bc309f02f6/assays/ASSAY-2026-0004/evidence/separate-test-2026-12-16/README.md#L30
[smaller]: https://github.com/chalkbadger/assay/blob/28181eb5765c8601f604a0a65c7813bc309f02f6/assays/ASSAY-2026-0004/evidence/summary.jsonl#L2-L3
[proxy]: https://github.com/chalkbadger/assay/blob/28181eb5765c8601f604a0a65c7813bc309f02f6/assays/ASSAY-2026-0007/index.md#L36
