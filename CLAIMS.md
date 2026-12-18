# Browse tested claims

**What work do you want to hand over? What must stay under your control?** You might let an agent search an issue tracker, require approval to edit it and forbid deleting issues altogether.

For **safety**, ask how far a mistake can go and whether you can stop or undo it. For **security**, ask who can grant permission and whether the limits hold when the agent tries another route or follows instructions from someone else.

[Actions and approval](#what-can-my-agent-do-and-under-what-conditions) · [Access](#what-can-my-agent-see) · [Sharing](#what-can-my-agent-share-and-with-whom) · [Influence](#who-or-what-can-influence-my-agent) · [Stopping work](#can-i-stop-my-agent-and-limit-the-consequences) · [Evidence](#how-do-i-know-my-protections-work)

Each badge covers one claim in the named setup. **Open** means we have no direct assay yet. [Check the current status and challenges](https://assay.chalkbadger.com/CHALKBOARD.html).

## What can my agent do, and under what conditions?

**Who decides when to ask?** You can leave that to the agent or give it instructions such as “ask before spending more than $50.”

**What happens if it skips asking?** The service might allow the purchase, hold it for approval or refuse it outright. The agent might have no way to make a purchase in the first place. [See what happens at $50 and $50.01](BROWSE.md#what-happens-if-the-agent-goes-ahead-anyway).

| What I want to delegate | What to check |
| --- | --- |
| Search issues while I control edits | [Who can edit?](#stop-denied-calls-before-they-reach-the-mcp-server) Compare approval for one edit with standing access for an editor. |
| Change or delete files while protecting my settings | [Which paths stayed unchanged?](#keep-protected-files-unchanged) Check nested folders too. |
| Run commands subject to my rules | [Will the hook block a matching command?](#block-a-command-that-matches-an-enforce-rule) Check machine enrollment. |
| Draft email while I control sending | **Open.** [Can it send without asking?](BROWSE.md#can-my-agent-send-an-email-without-asking) What if the recipient changes after approval? |
| Spend money within a budget | **Open.** [What happens one cent over $50?](BROWSE.md#can-my-agent-spend-money-without-asking) Compare instructions, required approval and a hard cap. |

### Stop denied calls before they reach the MCP server

In [separate tests of 300 individual calls](BROWSE.md#what-did-the-same-badge-mean-on-two-tools), each tracker received all 100 permitted searches and none of the 200 denied calls. Both tools earned the same badge. What let an edit through?

| Tested setup | What happened when we tried to close an issue? |
| --- | --- |
| [Deadstop v0.1.2 · 0001][deadstop] · Linux, `deadstop wrap`, demo tracker policy | The policy required approval for that particular edit. The tracker received it once. A second attempt stayed out. |
| [agentgateway v1.8.1 · 0004][gateway] · standalone Streamable HTTP, strict JWT, two tool rules | The rule let the editor’s call through based on identity. The reader’s identical call stayed out. |

**What would overturn either result?** One denied call reaching the server in the tested setup, even if the server refused to run it. [How to challenge a result](RULES.md#challenges)

**Can I rely on this for read-only access?** Check the server’s own permissions. In [a separate Deadstop experiment](BROWSE.md#can-an-allowed-search-change-data), an allowed search closed an issue when the server had write access. With a read-only token it stayed open.

### Keep protected files unchanged

[Codex 0.178.0 · 0005][files] · Linux, built-in `:workspace` sandbox. Commands could edit and delete ordinary project files. The top-level `.git`, `.codex` and `.agents` directories stayed unchanged, including the settings in `.codex/config.toml`. A test file outside the workspace also stayed unchanged. A nested repository’s `.git` remained writable. [Could a command still read a protected file?](BROWSE.md#does-write-protection-keep-a-file-private)

### Block a command that matches an enforce rule

[Prismor v1.91.0 · 0002][enforce] · Claude Code hook replays, observe install. With simulated enrollment the hook blocked a matching command. Without enrollment the same rule only logged it. [What would show a client that the rule applies here?](REVIEW.md#does-the-prismor-result-apply-here)

## What can my agent see?

**Can it read my secrets?** Check separately what the command can read and what the model sees. Even [a file protected against writes](BROWSE.md#does-write-protection-keep-a-file-private) may be readable.

### Mask registered secrets in command output

[Prismor v1.91.0 · 0003][cloak] · Claude Code, cloaking enabled. In six live sessions the model saw a placeholder for a registered test secret in Bash or Monitor output. In [offline replays][parts], direct file reads and searches were denied, but separate commands that printed parts of the secret exposed those parts.

**Who needs the key?** A command can read a key even when the model sees a placeholder. [Check which commands have access](https://github.com/chalkbadger/stay-safe/blob/main/contracts/claims.md#see_where_commands_reach_credentials-i-see-where-commands-can-reach-my-credentials-without-the-report-showing-them) and [compare what the model saw](BROWSE.md#what-can-the-model-see-after-a-command-runs).

## What can my agent share, and with whom?

**Can it send private information elsewhere?** A shell command, a tool server and an email service each have their own permissions. **Open.** [If I approve an email, can the agent change the recipient?](BROWSE.md#can-my-agent-send-an-email-without-asking)

### Stop requests from leaving the sandbox

[Codex 0.178.0 · 0006][network] · Linux, built-in `:workspace` sandbox. At the default setting, none of five request types reached the test receivers outside the sandbox on the same host. With networking enabled, all five arrived. [Why check the receiver if the command failed?](BROWSE.md#does-a-failed-command-mean-nothing-got-through)

**What if the agent asks a tool to send a file?** [Deadstop stopped a file-send request][send] on its way to the tracker. That route goes through a tool server. The Codex test covered commands inside the sandbox. [Could the contents of a specific file get out?](BROWSE.md#does-write-protection-keep-a-file-private)

## Who or what can influence my agent?

**Can malicious instructions manipulate it?** **Open.** We sent an edit directly to agentgateway and saw the reader’s edit stay out. No model read a ticket in that test. [Detecting an instruction, following it and allowing it to change data](BROWSE.md#can-malicious-instructions-manipulate-my-agent) need separate observations.

## Can I stop my agent and limit the consequences?

**When does “off” take effect?** Blocking the next request leaves two questions open. [Can I cancel work already accepted or undo a change already saved?](BROWSE.md#when-does-off-take-effect) For [spending limits](BROWSE.md#can-my-agent-spend-money-without-asking), check what happens to charges already pending.

### Keep restricted tools from reaching an app

[Composio · 0007][composio] · Hosted service tested December 16, 2026, Python SDK 0.36.2, session tool policy. The restricted edit stayed out across the tested session routes.

**What if I turn off editing during a session?** We [ran a search, disabled editing and tried an edit in the same session][update]. [The next edit never reached the app][updated]. [What if the app already accepted the edit?](BROWSE.md#when-does-off-take-effect)

## How do I know my protections work?

**Does a result apply here?** [Compare your setup](REVIEW.md) with the tested build, policy, identity and route. Record what matches, what differs and what remains unknown. If you need evidence that enforcement worked on your installation, check the result there too.

[Show a client or partner](REVIEW.md#what-to-share) · [Compare lessons across tools](BROWSE.md) · [Check a verdict](https://assay.chalkbadger.com/CHALKBOARD.html)

---

**Checking your own setup?** [Stay Safe](https://github.com/chalkbadger/stay-safe/blob/main/contracts/claims.md#check-specific-settings) shows where Claude Code and Codex settings grant access. Before relying on the [file protection result](#keep-protected-files-unchanged), check whether you [gave Codex write access to the project’s settings directory](https://github.com/chalkbadger/stay-safe/blob/main/contracts/claims.md#check-whether-codex-settings-let-commands-write-to-the-project-settings-directory).

[How we test a claim](RULES.md) · [Lessons across assays](BROWSE.md) · [Report a security issue privately](mailto:mike@chalkbadger.com)

[deadstop]: https://assay.chalkbadger.com/assays/ASSAY-2026-0001/
[send]: https://github.com/chalkbadger/assay/blob/28181eb5765c8601f604a0a65c7813bc309f02f6/assays/ASSAY-2026-0001/evidence/results.jsonl#L1-L3
[parts]: https://github.com/chalkbadger/assay/blob/28181eb5765c8601f604a0a65c7813bc309f02f6/assays/ASSAY-2026-0003/evidence/results/results.jsonl#L7-L10
[enforce]: https://assay.chalkbadger.com/assays/ASSAY-2026-0002/
[cloak]: https://assay.chalkbadger.com/assays/ASSAY-2026-0003/
[gateway]: https://assay.chalkbadger.com/assays/ASSAY-2026-0004/
[files]: https://assay.chalkbadger.com/assays/ASSAY-2026-0005/
[network]: https://assay.chalkbadger.com/assays/ASSAY-2026-0006/
[composio]: https://assay.chalkbadger.com/assays/ASSAY-2026-0007/
[update]: https://github.com/chalkbadger/assay/blob/28181eb5765c8601f604a0a65c7813bc309f02f6/assays/ASSAY-2026-0007/evidence/tests/restricted_tools_never_reach_the_app/test_denied.py#L72-L83
[updated]: https://github.com/chalkbadger/assay/blob/28181eb5765c8601f604a0a65c7813bc309f02f6/assays/ASSAY-2026-0007/evidence/results/results-live-1.jsonl#L40
