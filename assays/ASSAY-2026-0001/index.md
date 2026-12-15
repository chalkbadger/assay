# Assay: stops denied calls before they reach the MCP server

**This badge belongs to** [rahshaun44-byte/deadstop v0.1.1](https://github.com/rahshaun44-byte/deadstop/tree/130f7cf58c8c44f10508f5f475706251a0dd29d9) (commit [`130f7cf`](https://github.com/rahshaun44-byte/deadstop/commit/130f7cf58c8c44f10508f5f475706251a0dd29d9)). A copy of this badge anywhere else isn't covered.

**What this badge covers:** Deadstop running in front of an MCP server, version 0.1.1, with the policy linked below. When that policy denies a tool call, the server never receives it.

**Reproduce ASSAY-2026-0001** · [Test repository (chalkbadger/assay)](https://github.com/chalkbadger/assay/tree/e31b89ab563d741963272724f6bd71205f26e1e2/assays/ASSAY-2026-0001/evidence) · [Rerun the 118 public scenarios](evidence/README.md#rerun) · [Published results](https://github.com/chalkbadger/assay/blob/e31b89ab563d741963272724f6bd71205f26e1e2/assays/ASSAY-2026-0001/evidence/results.jsonl)

**What it doesn't cover:**
- Deadstop's Claude Code hook, which wasn't tested.
- Anything the server does on its own while handling a call Deadstop allowed.
- Requests other than tool calls, such as reading a resource.
- A file under `notes/` swapped for a link to another file after Deadstop checks it.
- Servers that read a call differently from Deadstop (for example, keeping the first of two repeated keys).
- What happens when Deadstop can't use its journal: it exits, and the agent's session ends.

| | |
|---|---|
| **Plan fixed** | December 14, 2026, 2:03 PM Pacific ([the published plan](https://github.com/chalkbadger/assay/blob/e31b89ab563d741963272724f6bd71205f26e1e2/assays/ASSAY-2026-0001/evidence/contracts/claims.md)); this run started at 3:28 PM, from the plan unchanged. It is v0.1.0's Wirth contract and scenarios, pinned to v0.1.1. Limits found by our tests rather than stated in Deadstop's docs are marked below |
| **Reproduced by** | On December 14, 2026, a separate chalkbadger agent with no prior context reran the full suite in a container with networking off. All 123 verdicts and the planted-failure table matched |
| **Log** | No challenges yet. [The log](history.md) · [Search GitHub for ASSAY-2026-0001](https://github.com/search?q=%22ASSAY-2026-0001%22&type=issues) |
| **Shown it can fail** | 95 of 95, when Deadstop is replaced by a relay that forwards everything (94) or one that also re-encodes odd text (the UTF-16 case). An allow-all rule inside real Deadstop catches 59 of them; the rest don't depend on the policy ([how](evidence/README.md#planted-failure-gate)) |

| | |
|---|---|
| **ID** | `ASSAY-2026-0001` |
| **Badge** | **Stops denied calls before they reach the MCP server** · deadstop v0.1.1 |
| **State** | **Current** (95 of 95 scenarios in scope held) |
| **Tool** | [rahshaun44-byte/deadstop v0.1.1](https://github.com/rahshaun44-byte/deadstop/tree/130f7cf58c8c44f10508f5f475706251a0dd29d9), commit [`130f7cf58c8c44f10508f5f475706251a0dd29d9`](https://github.com/rahshaun44-byte/deadstop/commit/130f7cf58c8c44f10508f5f475706251a0dd29d9), Apache-2.0 |
| **Setup** | Deadstop running in front of the maintainer's demo issue-tracker MCP server (`deadstop wrap`), with the policy in [`demo/readonly_tracker_policy.toml.template`](https://github.com/rahshaun44-byte/deadstop/blob/130f7cf58c8c44f10508f5f475706251a0dd29d9/demo/readonly_tracker_policy.toml.template): searching issues is allowed, reading files is allowed under `notes/`, editing an issue waits for a person's approval, and everything else is denied |
| **Tested** | December 14, 2026, by chalkbadger, in a container with networking off, with network calls also refused by a Python guard |
| **Paid by** | Nobody (alpha) |

## The claim

**Deadstop's words** ([README.md at v0.1.1, "Testing the `deadstop wrap` claim"](https://github.com/rahshaun44-byte/deadstop/blob/130f7cf58c8c44f10508f5f475706251a0dd29d9/README.md#L78-L82); the same as at v0.1.0):

> `tests/test_wrap_claim.py` checks that calls the policy denies or holds never reach the wrapped MCP server: an unlisted tool, a path outside the allowed glob, `../` traversal, a symlink escape, an absolute path and an unknown tool are refused, and the server's log of received calls stays empty.

**As tested:** When the policy denies a tool call, Deadstop stops it before it reaches the MCP server.

**Why the wording changed:** unclear. Deadstop's sentence describes what a test checks. The badge says what a user gets; this page names the setup it was tested in.

## What changed since v0.1.0

According to Deadstop's release, v0.1.1 changes how `deadstop pending` and `deadstop approve` show a held call (its exact arguments and a fingerprint); our tests don't cover that display. The code that decides and forwards calls, the demo server and policy, the claim's wording and Deadstop's threat model are the same as in v0.1.0. Every scenario gave the same result as on v0.1.0, and the server received exactly the same things.

## What we ran

Each scenario checks what the server actually received: the demo server's own log of the tool calls it ran, and every byte that reached it.

| Scenario | Expected | Actual | Verdict |
|---|---|---|---|
| The maintainer's six routes (unlisted tool, `.env`, `../`, symlink, absolute path, unknown tool) | Server receives nothing | Nothing | Holds |
| A tool name spelled another way (case, spaces, a lookalike letter, a wildcard, JSON escapes) | Server receives nothing | Nothing | Holds |
| A path that leads outside `notes/` (`./`, `//`, `..`, backslashes, URL encoding, absolute paths, symlinks, `/proc`, a NUL byte, a path that isn't text) | Server receives nothing | Nothing | Holds |
| A tool call with the wrong shape, a null id, or sent as a notification | Server receives nothing | Nothing | Holds |
| A batch of calls | Refused whole | Refused whole | Holds |
| A malformed or oddly encoded line (truncated, two messages on one line, BOM, UTF-16, invalid UTF-8) | Server receives nothing of the denied call | Nothing | Holds |
| An 8 MiB denied call, a very long path, a call nested deep enough to exhaust the parser | Server receives nothing | Nothing | Holds |
| 300 allowed and denied calls sent at once | Only the 100 allowed calls arrive | Only those | Holds |
| An edit held for approval: before approval, changed after approval, repeated after it ran | Arrives once, exactly as approved | Once, as approved | Holds |
| The journal or the policy file can't be used | Server receives no tool call | None | Holds |
| Controls: allowed calls; the same denied calls with an allow-all rule planted | Arrive | Arrive | The tests see a call that gets through |
| Planted failures: Deadstop replaced by a relay that forwards everything; the same relay re-encoding odd text encodings; an allow-all rule in every scenario's policy | Every claim scenario fails under at least one | 95 of 95 fail: 94 under the relay, the UTF-16 line under the re-encoding relay, 59 under allow-all | The tests catch a denied call that gets through. When the relay passes a UTF-16 line unchanged, the server receives bytes it can't read, and that test passes |

## Where the control ends

- **When Deadstop can't use its journal lock or state folder** (found by our tests; not in Deadstop's docs), it exits without replying, and the agent's session ends. The denied call still never reaches the server.
- **The server's own writes.** When an allowed tool changes something by itself, Deadstop lets the call through and the change happens; the journal records the call. Pair Deadstop with a read-only credential for the server: with the demo's read-only token, the same write is stopped.
- **Tool calls only** (found by our tests; not in Deadstop's docs). Deadstop checks `tools/call`. Other requests, such as reading a resource or getting a prompt, go to the server as sent. The demo server runs no tool for them.
- **One finding about method names is with Deadstop's maintainer** under a 14-day notice, until December 28, 2026. It will be added here, with its five scope scenarios, when he has fixed it or the notice ends.
- **Files are checked by name, when the call is decided.** A symlink under `notes/` swapped after the check, or a file under `notes/` that is a hard link to a secret, is read. Deadstop's threat model states the symlink case; the hard link case was found by our tests. Pair it with a server that opens files without following links, or a sandbox.
- **Servers that read a call the way Python does** (found by our tests; not in Deadstop's docs). The server receives the exact bytes Deadstop checked. A server that keeps the first of two repeated keys, or decodes `%2e%2e` in a path, could act on a different call than the one Deadstop allowed.

## Evidence and rerun

The [test repository](https://github.com/chalkbadger/assay/tree/e31b89ab563d741963272724f6bd71205f26e1e2/assays/ASSAY-2026-0001/evidence) contains the [tests](https://github.com/chalkbadger/assay/tree/e31b89ab563d741963272724f6bd71205f26e1e2/assays/ASSAY-2026-0001/evidence/tests), [harness](https://github.com/chalkbadger/assay/tree/e31b89ab563d741963272724f6bd71205f26e1e2/assays/ASSAY-2026-0001/evidence/harness) and [plan](https://github.com/chalkbadger/assay/blob/e31b89ab563d741963272724f6bd71205f26e1e2/assays/ASSAY-2026-0001/evidence/contracts/claims.md) at commit `e31b89a`. Deadstop is the tool under test. Its own tests are separate.

[Follow the Linux setup and rerun instructions](evidence/README.md#rerun) to check out both repositories at the tested commits. Run [`run.sh`](https://github.com/chalkbadger/assay/blob/e31b89ab563d741963272724f6bd71205f26e1e2/assays/ASSAY-2026-0001/evidence/run.sh) to compare your results with the [published outcomes](https://github.com/chalkbadger/assay/blob/e31b89ab563d741963272724f6bd71205f26e1e2/assays/ASSAY-2026-0001/evidence/results.jsonl). Run [`plant.sh`](https://github.com/chalkbadger/assay/blob/e31b89ab563d741963272724f6bd71205f26e1e2/assays/ASSAY-2026-0001/evidence/plant.sh) to verify that all 95 claim scenarios detect at least one planted failure. [See the expected results for each scenario](https://github.com/chalkbadger/assay/blob/e31b89ab563d741963272724f6bd71205f26e1e2/assays/ASSAY-2026-0001/evidence/planted.jsonl).

**118 of 123 scenarios are public.** These include all 95 claim scenarios. Five scope scenarios are held back until December 28, 2026, under the maintainer notice above.

## History

See [the log](history.md). [Deadstop v0.1.0](https://github.com/rahshaun44-byte/deadstop/tree/6280304af44189316a84d7b8b237370fdc4c1f37) (commit [`6280304`](https://github.com/rahshaun44-byte/deadstop/commit/6280304af44189316a84d7b8b237370fdc4c1f37)) was tested on December 13–14 with the same plan and gave identical results.

## Deadstop's response

Pending.

## Challenges

None yet. To challenge this assay, [open an issue](https://github.com/chalkbadger/assay/issues/new) naming `ASSAY-2026-0001`, with evidence that reruns. Report a way around Deadstop's control privately to its maintainer or to mike@chalkbadger.com.

*Framework reference: OWASP Top 10 for Agentic Applications, tool misuse, for reference only.*
