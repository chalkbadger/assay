# Assay

Assay by [chalkbadger](https://chalkbadger.com) tests the claims agent security tools make about themselves, and publishes what held so anyone can rerun or challenge it.

> **Alpha.** The terms and rules here will change as we learn from the first toolmakers. Changes are dated in [RULES.md](RULES.md).

- **[Why we test your tool](WHY.md):** for maintainers who found their tool here.
- **[Chalkboard](CHALKBOARD.md):** every current assay, with its open challenges and decisions.
- **[Proposed tests](PROPOSED.md):** claims tools make that have no published result yet. Anyone can request a test.
- **[Rules](RULES.md):** what an assay covers, how a claim is tested, how to show a badge, and how challenges work.

## Research cases

[What did my approval save?](cases/saved-credential/) A dummy password stayed in the main checkout after worktree removal. Stay Safe 0.3.2 omitted it from all 21 reports. Independent reproduction is pending.

## Adding an assay

Add the assay page at `assays/<ASSAY-ID>/index.md` with its bold lead sentence (the one-line result), and its badge at `badges/<ASSAY-ID>.json`. Add its **Disclosures** under the line that says who paid, as [the policy](RULES.md#conflicts-of-interest) lists. Give it a [claim family](RULES.md#claim-families): put `**Claim family:** [<family>](../../CHALKBOARD.md#<anchor>)` on the page's third line, `"family": "<family>"` in the badge JSON, and the family in the Chalkboard's Family column and its list of claim families. Put these two lines on the page where the "Use this badge" box belongs:

```html
<!-- use-this-badge: made by scripts/badges.py -->
<!-- /use-this-badge -->
```

Then make the badge's image, the box, and the link-preview card:

```sh
pip install pillow
python3 scripts/cards.py
```

This first runs `scripts/badges.py`, which writes `badges/<ASSAY-ID>.svg` and the page's box from the JSON. It then writes `assets/cards/<ASSAY-ID>.png` (the claim, tool and version, green for Enforced, blue for Guarded) and updates `_data/cards.yml`. Commit all of these with the assay. Run `scripts/cards.py` again whenever a badge's message or colour, or a page's lead sentence, changes.

When only a badge's JSON changes, such as after a rerun, `python3 scripts/badges.py` is enough and needs no Pillow. `python3 scripts/badges.py --check` fails when an image or box is missing or out of date. It runs on every pull request.

## Terms

**Assay.** A provisional, accepted claim about a target implementation: one claim, one release, one setup, backed by evidence anyone can rerun. It stands until a challenge is accepted or the target changes.

**Target.** The implementation an assay is about: a tool, at a tagged release, in a stated setup.

**Badge.** A small indicator of an assay, placed at the target, usually in its README. It links to the assay's page.

**Assay page.** The assay's permanent record: what it covers and doesn't, the claim in the toolmaker's words and ours, the scenarios, where the control ends, how to rerun it, its history, and its challenges.

**Assay ID.** A permanent ID, such as `ASSAY-2026-0001`. Search for it to find the assay's evidence, challenges and decisions, wherever they were posted.

**Challenge.** Evidence that reruns, offered against an assay and filed under its ID. Every decision is recorded under the ID with its reasons:
- **Accepted:** the assay changes. It's narrowed to what still holds, or withdrawn.
- **Not accepted:** we explain why, with a run, for example because the case was already listed under "What it doesn't cover".

**States.** An assay is **current** (it stands for the release tested, and stays green on a newer release until we rerun it), **failed on a newer release** (a rerun broke the claim; yellow), **not retested** (a newer release went 30 days without a rerun; gray) or **withdrawn** (a challenge was accepted and nothing that held remains). An assay that isn't current still stands for the release it names, and a withdrawn assay stays visible with its reason.

**Chalkboard.** The public list of every assay, with its open challenges and decisions.

**chalkbadger.** Chalk, because every assay is provisional and can be challenged. A badger, because it makes badges.
