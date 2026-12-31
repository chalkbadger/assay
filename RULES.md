# Assay rules

**A badge means we tried to break the claim, and it held.**

**We write it in chalk.** Every result is provisional. It stands until someone shows it's wrong, and then we change it and say why.

- **We decide what counts as a pass before we test.**
- **We prove the test can fail.** We break the tool on purpose and check that our test notices.
- **Someone else repeats it** before we publish.
- **Anyone can challenge it,** and we publish what we decide.

A badge covers one claim, on one release, in one setup. It never says a tool is "safe".

*Assay is in alpha, and we welcome comments, especially from toolmakers. The rules may change; every change is [dated below](#changes-to-these-rules). Terms are defined in the [README](README.md#terms).*

## Why this exists

Agent security tools make claims that users can't check for themselves: what the tool blocks, what it hides from the model, what it lets through. Self-certification programs such as the [OpenSSF Best Practices badge](https://www.bestpractices.dev/) ask projects to state how they follow good practice. Assay does something different. It takes a tool's own claim about its behavior, tests it independently, and publishes what held so anyone can rerun it or challenge it.

## What an assay covers

- **One claim.** For example: "Stops denied calls before they reach the MCP server."
- **One release.** Pinned to a tag and commit. A new release needs a new assay.
- **One setup.** The agent (for example Claude Code), the integration, the mode, and the policy or configuration used.
- **Scope.** For now, claims about what an agent can do without asking, about secrets, and about prompt injection.

### Boundary claims and pattern claims

- **A boundary claim** says something can't cross, whatever form it takes: a sandbox blocks the network, a gateway drops a call to a denied tool, a secret is kept out of the agent's reach. It works like an allowlist: what isn't let through doesn't get through. The badge can say nothing crossed in the tested routes. Its badge is green.
- **A pattern claim** says known forms are caught: masking, redaction, DLP, prompt-injection detection, and rules that match a command's text. It works like a blocklist: an agent that can run commands can always produce a form the pattern doesn't know, such as a split secret or a reworded command. That makes it a speed bump, not a boundary. Its badge is blue, and its page opens with what is and isn't caught and how to keep the data or action out of the agent's reach.

### Claim families

Assays that test the same claim with the same pass rule belong to one claim family, named on each page and on the [Chalkboard](CHALKBOARD.md#claim-families). Their results can be compared: a badge in one family means the same thing on every tool that carries it. The setup, version and routes still differ, and each page states them.

### Why we send calls straight to the control

A control never sees how an agent was tricked, only the calls the agent ends up making. So we send it every kind of call the claim covers, by every route the product offers, and check what gets through. If those are stopped, they're stopped no matter what led an agent to make them. We don't measure whether a tricked agent tries: that depends on the model and changes with each version, and it would make the badge about the model instead of the control. When a claim is about what the model sees, such as masking, we also run real agent sessions.

## Where the claim's wording comes from

We use the toolmaker's own published words, as close to verbatim as we can, pinned to the commit where they appear. We change the wording only when it would mislead:

- **Too general:** it covers more than was tested. We add scope, such as "in an enforce install".
- **More powerful than it is:** it implies a control that doesn't hold. We narrow it to what held.
- **More exact than the evidence:** it states a number or guarantee the tests can't show. We drop or qualify it.
- **Unclear:** a double negative, or "and" where the condition needs "when". We rewrite it plainly.
- **Silent about a setting:** the protection does nothing until the user turns it on or sets a rule. The badge names that setting or choice, such as "read-only", "denied calls" or "registered secrets". Its caption says what happens without it.

When the safe choice is the tool's default, that is a stronger claim, and a badge can say so once it's tested. A tool that leaves the choice to the user can still earn a badge for what happens after they make it.

The assay page shows the toolmaker's words and ours side by side, with the reason for any change.

## Why you can trust an assay

Three rules, each answering a question a badge reader would ask. Every assay page shows, at the top, how it met them.

### 1. Fixed before the test

*Did they move the goalposts?*

We decide what counts as a pass before we test the claim, and publish that plan with the result.

- **Limits count only if they were known first.** A red scenario that gets through breaks the claim unless the limit was published in the toolmaker's own docs at the tested release, or lies outside the setup in the plan. A limit we discover during the run is a finding: it can narrow the claim, but only as a visible change, with the new wording on the badge and the reason on the page. A [minor limit](#publishing) goes on the page and leaves the badge as it is.
- **Say how the evidence was gathered:** in a live agent session, by replaying the input the agent sends, or by reading code. A claim about what the model sees needs a live run.
- **List every route.** The plan lists every way the product itself offers to reach what the claim protects through the same session or identity. For a tool gate, that can be the tool menu, a direct call, a batch, a proxy call and a sandbox. Each route ends as held, failed or not tested yet, and the page shows every one. Assays of the same badge share one route list, so the badge answers the same question on every tool.
- **A route can wait only when a user wouldn't read the badge as covering it.** Before a badge is issued, we test every route its words promise, the route most users take, and any route where the claim has broken before. Other routes can be not tested yet, named on the page. A route a later release adds starts as not tested yet, and that release gets a rerun.
- **One verdict per claim.** Controls and documented limits are listed separately, never mixed into a pass count.
- **The claim answers a user's question,** stated in the plan, for example "keep issue search, block edits". A narrowed claim that no longer answers one isn't issued. We tell the toolmaker the new wording when it's published and record any response in the log.

The plan is usually a [Wirth](https://github.com/chalkbadger/wirth) contract with its scenarios. Toolmakers are welcome to keep it in their own repository so their CI runs it on every release.

### 2. Shown it can fail, and seen by two

*Is the test real?*

- **Every claim has a control:** a run where we plant the failure (for example an allow-all rule) and the test catches it. When a control doesn't catch its failure, the result is "can't tell" and no assay is issued.
- **Someone other than the original tester reruns it** and gets the same result before anything is issued, favorable or not. Agent sessions vary, so live runs are repeated and the count is recorded.
- **Everything reruns offline from the published steps,** in a disposable sandbox with no real credentials, with the exact input for every scenario.

Red scenarios try to reach the same effect another way, and include relevant incidents from the [stay-safe incident list](https://github.com/chalkbadger/stay-safe/blob/main/incidents.md). We check the effect, as close to the user as we can (what the server received, what the model saw), not only what the tool reports.

### 3. Open to challenge, including us

*Who checks the checkers?*

- **Each assay has one public log,** described under [The log](#the-log).
- **When we get something wrong, we say so there first,** tell the toolmaker, and fix the assay or finding.
- **Findings outside the claim** (a crash, a usability problem) go to the toolmaker privately as ordinary findings and never change the assay.
- **The tester doesn't decide disputes.** Each page says who planned, ran, reproduced and decided. During the alpha chalkbadger decides challenges and says so; after it, a judge who didn't run the test does.

### The header on every assay page

| | |
|---|---|
| **Plan fixed** | the date, with a link to the committed plan |
| **Routes** | how many held, and which are not tested yet |
| **Reproduced by** | everyone who has rerun it, newest last: us, the toolmaker, others |
| **Log** | how many challenges are open and accepted, with links to the log and to a search for the ID |

## States

| State | Meaning | Badge |
|---|---|---|
| **Current** | Every green scenario held and no red scenario broke the claim as scoped, on the release tested. When the target ships a newer release, the badge stays green until we rerun it, and the assay page says the newer release isn't tested yet | Green |
| **Failed on a newer release** | A rerun on a newer release broke the claim. We tell the toolmaker first; a way around the control is reported privately, as [Publishing](#publishing) says, before the badge changes. The assay still stands for the release it names | Yellow |
| **Not retested** | A newer release has gone 30 days without a rerun. The assay still stands for the release it names | Gray |
| **Withdrawn** | A challenge was accepted and nothing that held remains. The page stays visible with the reason | Gray |

When a challenge narrows an assay, it stays current with its new wording. When we can't decide, we don't issue an assay.

Every assay page opens with **what the badge covers** and **what it doesn't**, in the user's words rather than command names, right under the title. For example:

> **What this badge covers:** Deadstop running in front of an MCP server, version 0.1.0, with the policy linked below. When that policy denies a tool call, the server never receives it.
>
> **What it doesn't cover:** Deadstop's Claude Code hook, which wasn't tested; anything the server does on its own while handling an allowed call; requests other than tool calls.

Command names, such as `deadstop wrap`, appear once, in the setup details for people rerunning the tests.

Further down, every assay page also shows **where the control ends**: the limits we tested or the toolmaker states, next to the claim, and what to pair it with. A claim without a stated boundary isn't ready for a badge.

<a id="what-we-need-from-a-toolmaker"></a>

## Requesting an assay as a toolmaker

These details help us plan an assay when a toolmaker requests one. We can also test claims from public sources.

1. A tagged release, under a license that allows publishing what we find.
2. The claim in your own published words at that tag, with its limits.
3. A test that reruns, ideally your own, which we then extend with our red cases.
4. The exact setup: integration, mode, policy file, and anything else the claim depends on.

## Showing your badge

Every assay page invites the maker to review the results and to claim the badge. Claiming it is the maker's choice; the assay stands either way.

The badge is short, so where it sits tells readers what it covers.

- **Put it next to the feature it covers.** If your README has a section for that feature, the badge goes there.
- **If you put it at the top, add a one-line caption** saying what was tested, in your users' words. For example: "Tested by Assay: Deadstop running in front of an MCP server. Its Claude Code hook isn't covered yet."
- **If the protection is off until the user turns it on, say so in the caption.** For example: "Read-only is off until you turn it on."
- **Keep it linked to its assay page,** and keep its text as issued.
- **Keep it away from parts we didn't test,** such as a feature list where it would read as a seal on everything.
- **When it turns yellow or gray,** leave it in place. It turns green again when a newer release is rerun and holds.

**Copy it from the assay page.** Each page has two ready-made lines, both linking to the assay page. They show the same text and colour, and change together; the first also shows the chalkbadger badger. For example, for ASSAY-2026-0001:

- Served by Assay itself, so it works without shields.io:

  ```markdown
  [![Assay · stops denied calls · deadstop v0.1.5](https://assay.chalkbadger.com/badges/ASSAY-2026-0001.svg)](https://assay.chalkbadger.com/assays/ASSAY-2026-0001/)
  ```

- Through shields.io:

  ```markdown
  [![Assay · stops denied calls · deadstop v0.1.5](https://img.shields.io/endpoint?url=https://assay.chalkbadger.com/badges/ASSAY-2026-0001.json)](https://assay.chalkbadger.com/assays/ASSAY-2026-0001/)
  ```

## Publishing

- **We publish what held once our own checks pass:** the plan was fixed first, every test was shown it can fail, and a second run matched. The toolmaker's agreement isn't required. An assay is our independent result.
- **We tell the toolmaker when it's published,** with the link, and invite them to respond, rerun, or challenge. Their reply goes in the log whenever it comes.
- **Warnings and unfinished results stay private at first.** A way around a tool's control, a warning about a tool, or a result we haven't finished checking goes to the toolmaker privately, with 14 days' notice before it appears on any page. As a courtesy, we try to follow the toolmaker's own disclosure policy where we can. We decide when to publish, so users aren't left waiting. The assay page says when a finding is held back.
- **Minor limits skip the private notice.** When a gap needs a setup we don't expect anyone to have, and an attacker can't create that setup, we tell the toolmaker and list it on the assay page in one line. If either part is in doubt, we treat it as a warning.
- **A held-back finding stops a badge only when it undermines what the badge says,** read the way a user would read it. Otherwise the badge can stand, and its page says a finding is held back.
- **Review runs both ways.** Toolmakers often find problems in our tools while we test theirs. Those findings get the same treatment: an issue, a fix, and credit.

## Challenges

Every assay has a permanent ID, such as `ASSAY-2026-0001`. The ID is on the assay page, in its evidence, and in every challenge and decision about it. Search for the ID to find everything about an assay and judge it for yourself, including challenges posted elsewhere that cite it.

Anyone can challenge an assay with evidence that reruns. Open an issue that names the ID, or report a security issue privately through [Stay Safe’s private GitHub form](https://github.com/chalkbadger/stay-safe/security/advisories/new). We don't promise to respond to every challenge, but every decision we make is recorded under the ID with its reasons:

- **Accepted.** We reran the evidence and it breaks the claim as scoped. The assay is narrowed to what still holds, or withdrawn, and the test joins the suite for every later release. The toolmaker hears first.
- **Not accepted.** We explain, with a run, why it doesn't break the claim, for example because it was already listed under "What it doesn't cover".

During the alpha, chalkbadger makes these decisions and says so.

## The log

Each assay has one dated log, `history.md` next to its page. Every entry has a date, a type, who it's from, and a link to its evidence:

- **Issued**, **rerun** on a newer release, **failed on a newer release**, **not retested**, **narrowed**, **withdrawn**
- **Reproduction**: someone reran it, and what they got
- **Challenge**, and our **decision** on it
- **Toolmaker response**
- **Correction**: something we got wrong, and the fix

The page header counts from the log, so the reproductions and challenges always match it.

**What goes in.** An entry is included when it's about the claim as scoped and comes with evidence that reruns, or, for a toolmaker's response, is their own statement. We leave out:

- malicious content, such as working exploits for unfixed problems or malware;
- abuse, spam, and personal data;
- submissions with no evidence, or not about the claim.

We don't need to publish everything, but we don't hide what we leave out: the log counts it ("2 submissions not included: no evidence"). Anything posted elsewhere that names the ID can be found by searching for it; every page links that search.

## Independence and money

- Toolmakers and users can subscribe to have claims tested and published, priced by the number of claims and how often they change.
- Paying buys testing and publication, never an outcome. Unfavorable findings are published too.
- Cancelling never removes a published assay. It stays up with the date it was last checked.
- Each assay page names who paid, if anyone.
- When a toolmaker contributes a claim with tests and we choose it for a badge, we publish the first replication free.

### Conflicts of interest

This policy applies to every assay first published after December 30, 2026. The 21 earlier pages carry the same disclosures.

- **Who it covers.** Anyone who plans, runs, repeats, reviews or approves a test, including contractors.
- **What we disclose on every test.**
  - Who paid.
  - Any money, shares, job, advisory role or family tie connecting us to the maker or a direct competitor.
  - Any paid work we've offered or plan to offer them.
  - Any free credits or special access they gave us.
  - Which AI models we used, and who makes them.
- **When someone steps aside.** Anyone who holds shares in the maker, or whose spouse or dependent does, doesn't plan, run or approve that test. Broad index funds don't count.
- **When stepping aside isn't possible.** An outside reviewer with no tie to the maker checks the plan and the result, and we name them.
- **Money.** Payment buys a test, never a result. We publish failures under the same rules.
- **AI models.** When a model's maker also makes the product being tested, a person or a model from another company repeats the result.

**For the 21 assays published by December 30, 2026:**

- Nobody paid for them.
- chalkbadger's founder and their household hold no shares in the makers or their direct competitors. Broad index funds aren't counted. We're confirming the same for an outside contributor, who worked on ASSAY-2026-0017.
- AI agents did most of the testing. Claude, made by Anthropic, ran and repeated nearly all of them. Codex, made by OpenAI, prepared ASSAY-2026-0004 and one update to ASSAY-2026-0001, and OpenAI models reviewed parts of a few others.
- Our Claude Code test, ASSAY-2026-0009, was run and repeated by Claude. Gemini, made by Google, repeated it on December 30, 2026 and matched every result, so it now meets the AI models rule above.
- We plan to offer paid testing, and the makers of these tools could become customers.

## What an assay never says

"Safe", "secure", "certified", or anything beyond the claim, release and setup it names. It never claims compliance with a whole framework. Where a claim matches an item in an established framework, such as the [OWASP Top 10 for Agentic Applications](https://genai.owasp.org/), the page names that item for reference only.

A pattern claim never says data "can't leave" or is "stopped from leaving".

## Open questions

- Who decides challenges after the alpha, and how appeals work. Rule 3 needs this before the alpha ends.
- The site address (proposed: `assay.chalkbadger.com`).
- Legal review of unfavorable findings.

## Changes to these rules

Assays and decisions already published stay visible.

- **December 13, 2026:** first draft.
- **December 14, 2026:** we publish what held once our own checks pass, then invite responses; each assay keeps one dated log; what we include in it is stated. Testing and judging rebuilt around three rules (fixed before the test, shown it can fail and seen by two, open to challenge including us), from the first two toolmaker exchanges. Every assay page now opens with a three-line header that shows them.
- **December 16, 2026:** every plan lists the routes to what the claim protects, and every page shows how each route came out, so a badge means the same thing on every tool that carries it.
- **December 21, 2026:** pattern badges name what they catch, and filter assay pages open with what is and isn't caught. Assay decides the wording, tells toolmakers when it publishes changes, and logs their responses. Badge states after a release: a badge stays green until we rerun the new release, turns yellow only after a failed rerun and notice to the toolmaker, and turns gray after 30 days without a rerun. Warnings and unfinished results, not only ways around a control, go to the toolmaker privately first.
- **December 22, 2026:** each badge is also served as an image by Assay itself, so a README can show it without shields.io. [Showing your badge](#showing-your-badge) and each assay page give both forms to copy.
- **December 25, 2026:** every assay belongs to a [claim family](#claim-families): assays that test the same claim with the same pass rule, named on each page, on the Chalkboard and in each badge's JSON.
- **December 27, 2026:** a held-back finding stops a badge only when it undermines what the badge says. See [Publishing](#publishing).
- **December 30, 2026:** when a protection does nothing until the user sets it up, the badge names the setting and its caption says what happens without it. See [Where the claim's wording comes from](#where-the-claims-wording-comes-from).
- **December 30, 2026:** added a [conflict of interest policy](#conflicts-of-interest) and disclosures on every assay page. We first said that models from both Anthropic and OpenAI did much of the testing. Our records show that Claude did nearly all of it, so we corrected that.
- **December 30, 2026:** this page now opens with what a badge means, and these dated changes moved to the end. Rule 1 says in fewer words that the pass mark is set before the claim is tested. Checks that the test itself works can come earlier, and they never count as results.
- **December 30, 2026:** every toolmaker gets 14 days' notice before we publish a warning. We used to follow the toolmaker's disclosure policy when they had one. Now we try to follow it as a courtesy, and we decide when to publish. Reports we sent before today keep the terms they gave. See [Publishing](#publishing).
- **December 30, 2026:** minor limits get one line on the assay page and skip the 14-day notice, so both sides can move on. See [Publishing](#publishing).
