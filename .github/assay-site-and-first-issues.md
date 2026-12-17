# Rolling out the Assay guide

**Can a reader decide what to delegate, identify what enforces the limit and say what still needs checking?** Start with the seven published results. Use the [Chalkboard](https://assay.chalkbadger.com/CHALKBOARD.html) for current status and the issues below for progress.

## First release

[**#25 · Find the protection behind a user question**](https://github.com/chalkbadger/assay/issues/25)

1. Review the [homepage](../README.md), [tested claims](../CLAIMS.md), [lessons](../BROWSE.md), [setup review](../REVIEW.md) and [writing guide](../WRITING.md) together. The six questions can stay familiar as examples grow. Email belongs under both actions and sharing. Spending belongs under approval and limits.
2. Before merging, have a new reader find a protected folder and a writable exception. Then ask, “I told my agent to ask above $50. The payment service caps purchases at $500. What stops a $60 purchase if the agent goes ahead?” Look for the distinction between guidance and enforcement. The purchase is hypothetical.
3. Check the navigation on desktop and mobile, including the maintainer route in [PR #24](https://github.com/chalkbadger/assay/pull/24) if it lands. Keep the Chalkboard records, evidence, permanent URLs and badges intact.
4. After approval and merge, check the deployed site from the homepage and the Chalkboard. Follow all six questions and open each initial report. If navigation breaks, fix or revert the guide changes while preserving published records.

## Two pilots after the guide links are stable

| Work | First task | What would justify expanding? |
| --- | --- | --- |
| [#26 · Compare a claim from a badge](https://github.com/chalkbadger/assay/issues/26) | Give a reader the Deadstop or agentgateway badge. Ask, “I want the agent to search issues, and I want to approve every edit. What would you check?” | They can distinguish per-edit approval from access by identity. They also check [what the server can do during a search](../BROWSE.md#can-an-allowed-search-change-data). |
| [#27 · Check a setup and show a client](https://github.com/chalkbadger/assay/issues/27) | Have an installer and a reviewer use the [dated record](../REVIEW.md#what-to-share). Give them only a Deadstop version or only Prismor hook files. | They identify the missing revision or enrollment check, distinguish local observations from public evidence and state what would change their decision. |

If a reader concludes the tracker is read-only or their installation is verified, find the wording behind that conclusion, change it and repeat the task. Expand each pilot to the remaining results once readers can explain the distinction.

## Record the decision

Use these prompts in each pilot. Share only anonymized observations in public issues. Leave out private settings, paths, credentials and customer details.

- **Before reading** — What were you about to approve, install or change?
- **Evidence** — Which result or missing condition mattered?
- **After reading** — Did you proceed, change a permission, ask for more evidence or decline? What remains unknown?

When a new product repeats a test, add it under the existing claim if the promise and destination match. Preserve its own verdict and history. [Look for differences a user can act on](../WRITING.md#when-the-verdict-repeats). Confirmation alone is valuable.

## Later connections

- [Stay Safe #455](https://github.com/chalkbadger/stay-safe/issues/455) tracks a link from MCP settings to the public index. Revisit it when a maintainer links evidence beside installation instructions and an independent installer cites it in a decision. Keep scanning offline and private settings out of the URL.
- [Stay Safe #510](https://github.com/chalkbadger/stay-safe/issues/510) tracks opt-in comparison with a downloaded file. It depends on a stable result format, public hook evidence and [script identification](https://github.com/chalkbadger/stay-safe/issues/238). A file match still leaves enrollment and effective policy open.
