# Why we test your tool

If you found this because we tested a tool you build: thank you for building it. Here's why we did, and what happens next.

## The problem

People hand AI agents their code, their accounts and their secrets. A lot of the talk about agent risk is scary and abstract. The answer is mundane: controls that really work, like an off switch, so you know what an agent can and can't do. Tools like yours provide those controls.

But users can't check a control for themselves. "Blocked" in a log isn't the same as "never arrived". Testing a control properly is tricky, and a vendor's own tests aren't independent. So most users take the README's word for it.

## What we do

We take one claim a tool makes about itself, in its own words, and test it independently on one release and one setup. We fix the plan before testing, show that the test catches a planted failure, and have someone else rerun it. Then we publish what held, with everything needed to rerun it, on the [Chalkboard](CHALKBOARD.md).

Trust comes from challenges and responses. Every result is open to challenge, including from you, and we publish our mistakes in the assay's log.

## Why your tool

- **You made a claim users rely on**, about what an agent can do without asking, about secrets, or about prompt injection. That's our whole scope for now.
- **Many people use it, or it's a direct way to get a control people need.** We start where a tested claim helps the most users.
- **The same claim appears across tools.** A badge such as "Denied tool calls never reached the MCP server" means the same thing on every tool that carries it, so users can compare.

Being tested isn't an accusation. Most of what we test holds. Nobody paid for any assay published so far, and we don't sell results.

## If something didn't hold

We tell you privately first and give you time to fix it, under your security policy or 14 days. The public record then says what changed.

## What you can do

- **Review our results.** Tell us what we got wrong, what we missed, and what your users would most want tested next. Open an issue naming the assay ID, or email mike@chalkbadger.com.
- **Claim your badge.** Each assay page has the markdown. Put it next to the feature it covers.
- **Keep it current.** Badges name a release. We're glad to test a release candidate so the badge is green the day you ship.

Assay is in alpha, run by [chalkbadger](https://github.com/chalkbadger). The [rules](RULES.md) say exactly how testing, publishing and challenges work.
