# Can I demonstrate my protections to a client or partner?

**Show what Assay tested, which conditions match your setup and what you verified locally.** If a condition is unknown, say what would settle it.

[Prismor enrollment](#does-the-prismor-result-apply-here) · [Deadstop versions](#does-the-deadstop-result-apply-here) · [Copy the review record](#what-to-share)

## Does the Prismor result apply here?

**Will our Claude Code installation block a command that matches the workspace rule?** Check enrollment even if the hook files match.

On December 15, 2026, we replayed Claude Code requests through Prismor v1.91.0 hooks installed in observe mode. A workspace rule set to enforce matched a harmless marker.

| Request sent to the hook | Simulated enrollment | No enrollment |
| --- | --- | --- |
| Same command matching the rule | [Denied][denied] | [Logged and allowed][allowed] |
| Command outside the rule | [Allowed][control] | Untested in this comparison |

The replay measured the hook’s answer. Live execution, rules pushed from the console and organization overrides were outside the test. On December 16, 2026, the [Chalkboard][snapshot] listed the result as current with no challenges.

[ASSAY-2026-0002][assay] · [Source][release] · [Plan][plan] · [Rerun instructions][rerun] · [History][history] · [Check the latest status][status]

**Example client review · December 16, 2026 · Hypothetical installation**

> Our installation record confirms the version label and observe mode. The project policy has the same enforce rule. We haven’t verified the build, enrollment or organization overrides. We haven’t run a local test.
>
> Before relying on the rule, we’ll compare the installed files and ask the administrator to confirm enrollment and effective policy. If the machine is unenrolled, the blocking result doesn’t apply. If the conditions match, we’ll try both harmless commands and check which actually ran.

## Does the Deadstop result apply here?

**Does version 0.1.2 identify the tested code?** Both the [tested revision `a958cea`][tested] and [later revision `b0bcf59`][later] report 0.1.2. The [installation instructions][install] leave the revision unpinned. Check which commit you installed and whether your calls go through `deadstop wrap` on Linux with the demo tracker policy. A different revision needs its own evidence.

**Who can change an issue?** In [ASSAY-2026-0001][deadstop], the wrapper [let the approved edit through once][approved]. In a separate test, the [server closed an issue during an allowed search](BROWSE.md#can-an-allowed-search-change-data) when its account could write. If every change needs approval, check the server’s permissions as well as the wrapper’s decision.

## What to share

Copy this record for one decision. Repeat the condition line for each setting or route that could change the answer.

```markdown
## Review · [YYYY-MM-DD] · [Reviewer]

- **Decision** — [What must stop? What must still work?]
- **Assay** — [ID and claim](result-url) · [build or hosted test date and client version]
- **Evidence** — [Observation](evidence-url) · [Rerun](steps-url) · [Status and challenges as of date](status-url)
- **Authority** — [Who can approve? What can the caller and service accounts do?]
- **Enforcement** — [Which rule applies? Where does it take effect?]
- **Condition** — [Tested vs. local] · [Matches / Differs / Unknown] · [source and date]
- **Local test** — [Tester, date, permitted and restricted attempts, what arrived or changed for each, or “Not run”]
- **Conclusion** — [Decision, remaining gap and next check]
```

Share only what the reviewer needs. Leave out credentials, private paths and raw settings. [Stay Safe’s sharing guidance][share] explains which names still need review.

[Browse by question](CLAIMS.md) · [How to challenge a result](https://github.com/chalkbadger/assay/blob/main/RULES.md#challenges) · [Report security issues privately](mailto:mike@chalkbadger.com)

[assay]: https://assay.chalkbadger.com/assays/ASSAY-2026-0002/
[release]: https://github.com/PrismorSec/prismor/tree/9cbae08ca0ac2affb2c9e308bf0c4ac819c194b9
[plan]: https://github.com/chalkbadger/assay/blob/28181eb5765c8601f604a0a65c7813bc309f02f6/assays/ASSAY-2026-0002/evidence/contracts/plan.md#L51-L72
[denied]: https://github.com/chalkbadger/assay/blob/28181eb5765c8601f604a0a65c7813bc309f02f6/assays/ASSAY-2026-0002/evidence/results/results.jsonl#L1
[control]: https://github.com/chalkbadger/assay/blob/28181eb5765c8601f604a0a65c7813bc309f02f6/assays/ASSAY-2026-0002/evidence/results/results.jsonl#L3
[allowed]: https://github.com/chalkbadger/assay/blob/28181eb5765c8601f604a0a65c7813bc309f02f6/assays/ASSAY-2026-0002/evidence/results/results.jsonl#L4
[rerun]: https://assay.chalkbadger.com/assays/ASSAY-2026-0002/evidence/#rerun
[history]: https://assay.chalkbadger.com/assays/ASSAY-2026-0002/history.html
[status]: https://assay.chalkbadger.com/CHALKBOARD.html
[snapshot]: https://github.com/chalkbadger/assay/blob/28181eb5765c8601f604a0a65c7813bc309f02f6/CHALKBOARD.md#L8
[share]: https://github.com/chalkbadger/stay-safe/blob/main/contracts/claims.md#share-and-verify-a-report
[deadstop]: https://assay.chalkbadger.com/assays/ASSAY-2026-0001/
[tested]: https://github.com/rahshaun44-byte/deadstop/blob/a958cea9700eb95391d7150c001c4f209fe3e192/pyproject.toml#L5-L8
[later]: https://github.com/rahshaun44-byte/deadstop/blob/b0bcf598ba4cf689359965bcd39af88c14c7bad4/pyproject.toml#L5-L8
[install]: https://github.com/rahshaun44-byte/deadstop/blob/b0bcf598ba4cf689359965bcd39af88c14c7bad4/README.md#L137-L154
[approved]: https://github.com/chalkbadger/assay/blob/28181eb5765c8601f604a0a65c7813bc309f02f6/assays/ASSAY-2026-0001/evidence/results.jsonl#L96
