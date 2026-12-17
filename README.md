# Assay

**If I turn an action off, can my agent still do it?**

Can I let my agent search issues without closing them? Draft emails without sending them? Buy supplies within a budget?

An off switch has to work even when the agent tries anyway. Assay by [chalkbadger](https://github.com/chalkbadger) tests the promises agent tools make. We try the restricted action, check what reached the destination and see whether permitted work still goes through. Anyone can inspect the evidence, rerun a test or challenge a result.

## What do you want to know?

- **[What can my agent do, and under what conditions?](CLAIMS.md#what-can-my-agent-do-and-under-what-conditions)** Can it [delete files](CLAIMS.md#keep-protected-files-unchanged), [send an email](BROWSE.md#can-my-agent-send-an-email-without-asking) or [spend money](BROWSE.md#can-my-agent-spend-money-without-asking)?
- **[What can my agent see?](CLAIMS.md#what-can-my-agent-see)** Can a command use a secret without showing it to the model?
- **[What can my agent share, and with whom?](CLAIMS.md#what-can-my-agent-share-and-with-whom)** Can private data reach another machine?
- **[Who or what can influence my agent?](CLAIMS.md#who-or-what-can-influence-my-agent)** Could instructions in a ticket cause an unwanted edit?
- **[Can I stop my agent and limit the consequences?](CLAIMS.md#can-i-stop-my-agent-and-limit-the-consequences)** What happens to work already underway?
- **[How do I know my protections work?](CLAIMS.md#how-do-i-know-my-protections-work)** Does the test cover my setup? What can I show a client?

## Can I allow searches and prevent edits?

In our first assay, we sent requests directly through [Deadstop](CLAIMS.md#stop-denied-calls-before-they-reach-the-mcp-server). The tracker received the permitted searches and none of the denied calls. [An edit that required approval arrived once, after approval](BROWSE.md#what-did-the-same-badge-mean-on-two-tools).

[Could a search still close an issue?](BROWSE.md#can-an-allowed-search-change-data) Yes. In a separate test we set the server to try. With write access it succeeded. With a read-only token the issue stayed open. **Check what the server can do as well as which calls it accepts.**

## Explore the results

- [Compare tested claims](CLAIMS.md) · [Lessons across assays](BROWSE.md) · [Check your setup](REVIEW.md)
- [How we write a report](WRITING.md)

[Stay Safe](https://github.com/chalkbadger/stay-safe#what-stay-safe-checks) reads your settings and explains what they allow. Assay tests what happens when the action is attempted. Each badge covers one claim in a specific setup.

> **Alpha.** The terms and rules here will change as we learn from the first toolmakers. Changes are dated in [RULES.md](RULES.md).

- **[Chalkboard](CHALKBOARD.md):** every current assay, with its open challenges and decisions.
- **[Rules](RULES.md):** what an assay covers, how a claim is tested, how to show a badge, and how challenges work.

## Terms


**Assay.** A provisional result for one claim about one target in one setup. Anyone can inspect the evidence, repeat the test or challenge the result.

**Target.** The implementation and setup we tested. For a tagged release, check the exact commit. For a hosted service such as [Composio](assays/ASSAY-2026-0007/), check the test date and client version. The result describes what the service did on that date.

**Badge.** A small indicator of an assay, placed at the target, usually in its README. It links to the assay's page.

**Assay page.** The assay's permanent record: what it covers and doesn't, the claim in the toolmaker's words and ours, the scenarios, where the control ends, how to rerun it, its history, and its challenges.

**Assay ID.** A permanent ID, such as `ASSAY-2026-0001`. Search for it to find the assay's evidence, challenges and decisions, wherever they were posted.

**Challenge.** Evidence that reruns, offered against an assay and filed under its ID. Every decision is recorded under the ID with its reasons.

- **Accepted:** the assay changes. It's narrowed to what still holds, or withdrawn.
- **Not accepted:** we explain why, with a run, for example because the case was already listed under "What it doesn't cover".

**States.** An assay is **current** (it stands for the release tested), **out of date** (the target has a newer release we haven't assayed) or **withdrawn** (a challenge was accepted and nothing that held remains). A withdrawn assay stays visible with its reason.

**Chalkboard.** The public list of every assay, with its open challenges and decisions.

**chalkbadger.** Chalk, because every assay is provisional and can be challenged. A badger, because it makes badges.
