# Reproductions on Deadstop v0.1.5

## December 28, 2026, Linux and macOS, offline

A separate chalkbadger agent with no prior context cloned the repository, checked out the committed run, and reran the written offline steps into new folders. It read only the harness notes and scripts. It ran on the same Mac as the first run, in fresh containers and a fresh virtual machine for each macOS test. We kept its report, not its raw output.

| Test | Result |
|---|---|
| Linux hook replay and both planted failures | every verdict the same |
| macOS: the Linux hook replay | every verdict the same; planted failures 133 of 133 and 120 of 120 |
| macOS: the hook on m1 to m6 | the same 72 rows |
| `deadstop wrap`, Linux: 128 scenarios | every verdict the same |
| `deadstop wrap`, macOS: 128 scenarios, 56 path rows, 16 accent rows | every verdict the same |

One recorded count, not a verdict, differed between Linux and macOS in both runs: in a known limit where a link is swapped after the check, the server got two calls instead of one.

## December 30, 2026, Linux, from this folder

A separate session followed [the published steps](../README.md#rerun) from a clean copy of this folder, on another computer.

- **Hook replay:** 415 of 415 cases, no outcome different from [`replay/v0.1.5/`](../replay/v0.1.5/). Raw output: [`results-2026-12-30.xml`](results-2026-12-30.xml).
- **Planted failures:** `plants.txt` identical.
- **Recorded live sessions, judged again:** both summaries identical, Linux and macOS.

The live sessions themselves haven't been repeated by a second tester.
