# Assay rules

*Draft, December 2026. Comments welcome, especially from toolmakers. Terms are defined in the [README](README.md#terms).*

> **Assay is in alpha.** These rules will change as we learn from the first toolmakers. When they change, we note it here with the date. Assays and decisions already published stay visible.
>
> - **December 13, 2026:** first draft.

An assay is a provisional, accepted claim about a target: one claim a tool makes, on one release, in one setup, that held up when someone independent tested it. Its badge points to it. Neither ever says a tool is "safe".

## Why this exists

Agent security tools make claims that users can't check for themselves: what the tool blocks, what it hides from the model, what it lets through. Self-certification programs such as the [OpenSSF Best Practices badge](https://www.bestpractices.dev/) ask projects to state how they follow good practice. Assay does something different. It takes a tool's own claim about its behavior, tests it independently, and publishes what held so anyone can rerun it or challenge it.

## What an assay covers

- **One claim.** For example: "Stops denied calls before they reach the MCP server."
- **One release.** Pinned to a tag and commit. A new release needs a new assay.
- **One setup.** The agent (for example Claude Code), the integration, the mode, and the policy or configuration used.
- **Scope.** For now, claims about what an agent can do without asking, about secrets, and about prompt injection.

## Where the claim's wording comes from

We use the toolmaker's own published words, as close to verbatim as we can, pinned to the commit where they appear. We change the wording only when it would mislead:

- **Too general:** it covers more than was tested. We add scope, such as "in an enforce install".
- **More powerful than it is:** it implies a control that doesn't hold. We narrow it to what held.
- **More exact than the evidence:** it states a number or guarantee the tests can't show. We drop or qualify it.
- **Unclear:** a double negative, or "and" where the condition needs "when". We rewrite it plainly.

The assay page shows the toolmaker's words and ours side by side, with the reason for any change.

## How a claim is tested

1. **Start from the user's question** where there is one, for example "keep issue search, block edits".
2. **Write the scenarios before running them.** Green scenarios show the claim holding. Red scenarios try to reach the same effect another way. Red cases include relevant incidents from the [stay-safe incident list](https://github.com/chalkbadger/stay-safe/blob/main/incidents.md).
3. **Check the effect, not the log.** We read what the agent would actually see and do (for a hook, its exit code and decision, as the agent reads them), not only what the tool reports.
4. **Run it in a disposable sandbox**, with no network and no real credentials, and record the exact input for every scenario.
5. **Make it rerunnable.** We publish the harness and steps, and someone else repeats an unfavorable finding before it is published. Toolmakers are welcome to keep the claim as a [Wirth](https://github.com/chalkbadger/wirth) contract that their own CI runs on every release.

## States

| State | Meaning | Badge |
|---|---|---|
| **Current** | Every green scenario held and no red scenario broke the claim as scoped, on the release tested | Green |
| **Out of date** | The target has a newer release we haven't assayed. The assay still stands for the release it names | Yellow |
| **Withdrawn** | A challenge was accepted and nothing that held remains. The page stays visible with the reason | Grey |

When a challenge narrows an assay, it stays current with its new wording. When we can't decide, we don't issue an assay.

Every assay page opens with **what the badge covers** and **what it doesn't**, in the user's words rather than command names, right under the title. For example:

> **What this badge covers:** Deadstop running in front of an MCP server, version 0.1.0, with the policy linked below. When that policy denies a tool call, the server never receives it.
>
> **What it doesn't cover:** Deadstop's Claude Code hook, which wasn't tested; anything the server does on its own while handling an allowed call; requests other than tool calls.

Command names, such as `deadstop wrap`, appear once, in the setup details for people rerunning the tests.

Further down, every assay page also shows **where the control ends**: the limits we tested or the toolmaker states, next to the claim, and what to pair it with. A claim without a stated boundary isn't ready for a badge.

## What we need from a toolmaker

1. A tagged release, under a license that allows publishing what we find.
2. The claim in your own published words at that tag, with its limits.
3. A test that reruns, ideally your own, which we then extend with our red cases.
4. Agreement that what we find is published whether or not the claim holds, with your response on the page.
5. The exact setup: integration, mode, policy file, and anything else the claim depends on.

## Showing your badge

The badge is short, so where it sits tells readers what it covers.

- **Put it next to the feature it covers.** If your README has a section for that feature, the badge goes there.
- **If you put it at the top, add a one-line caption** saying what was tested, in your users' words. For example: "Tested by Assay: Deadstop running in front of an MCP server. Its Claude Code hook isn't covered yet."
- **Keep it linked to its assay page,** and keep its text as issued.
- **Keep it away from parts we didn't test,** such as a feature list where it would read as a seal on everything.
- **When it turns yellow ("out of date"),** leave it in place. It turns green again when the new release is assayed.

## Before anything is published

- **You hear first.** Everything we find, favorable or not, goes to the toolmaker privately before it's published, with a reply window we agree on. Fix within the window and we retest.
- **Security issues follow your disclosure policy.** A finding that depends on an undisclosed vulnerability waits until it is fixed or the disclosure window ends.
- **Review runs both ways.** Toolmakers often find problems in our tools while we test theirs. Those findings get the same treatment: an issue, a fix, and credit.

## Challenges

Every assay has a permanent ID, such as `ASSAY-2026-0001`. The ID is on the assay page, in its evidence, and in every challenge and decision about it. Search for the ID to find everything about an assay and judge it for yourself, including challenges posted elsewhere that cite it.

Anyone can challenge an assay with evidence that reruns. Open an issue that names the ID, or report a security issue privately. We don't promise to respond to every challenge, but every decision we make is recorded under the ID with its reasons:

- **Accepted.** We reran the evidence and it breaks the claim as scoped. The assay is narrowed to what still holds, or withdrawn, and the test joins the suite for every later release. The toolmaker hears first.
- **Not accepted.** We explain, with a run, why it doesn't break the claim, for example because it was already listed under "What it doesn't cover".

During the alpha, chalkbadger makes these decisions and says so.

## Independence and money

- Toolmakers and users can subscribe to have claims tested and published, priced by the number of claims and how often they change.
- Paying buys testing and publication, never an outcome. Unfavorable findings are published too.
- Cancelling never removes a published assay. It stays up with the date it was last checked.
- Each assay page names who paid, if anyone.
- When a toolmaker contributes a claim with tests and we choose it for a badge, we publish the first replication free.

## What an assay never says

"Safe", "secure", "certified", or anything beyond the claim, release and setup it names. It never claims compliance with a whole framework. Where a claim matches an item in an established framework, such as the [OWASP Top 10 for Agentic Applications](https://genai.owasp.org/), the page names that item for reference only.

## Open questions

- Who decides challenges after the alpha, and how appeals work.
- The site address (proposed: `assay.chalkbadger.com`).
- Legal review of unfavorable findings.
