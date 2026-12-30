# MCP Toolbox for Databases v1.21.0: Oracle `readOnly: true` rejects the reported writes

**Claim family:** [Read-only check rejects known writes](../../CHALKBOARD.md#read-only-check-rejects-known-writes)

> **Pattern claim: a speed bump, not a boundary.** The read-only check rejects the writes that were reported and the forms the maker's fix tests. Other forms of a write may get past it ([what pattern claims mean](../../RULES.md#boundary-claims-and-pattern-claims)).

**What's covered.** In [Google MCP Toolbox for Databases v1.21.0](https://github.com/googleapis/mcp-toolbox/tree/546b0a379687e9128fd5016205992b290969e7cf), an Oracle source with `readOnly: true` rejected the `UPDATE` and `SELECT … FOR UPDATE` from the original report, and the maker's tests for the fix all passed. On v1.19.0, the last release before the fix, the same tests failed and a `DELETE` went through.

**What isn't.** The check catches the patterns tested. Other forms of a write may get past it. We tested the check, with the maker's unit tests and our own spot checks with controls, not a live Oracle database. **A database user that can't write is the real boundary**: connect each Oracle source as one.

**When a read-only Oracle tool ran `UPDATE`, `DELETE` or `SELECT … FOR UPDATE`, Toolbox v1.21.0 rejected it before it reached the database.**

[Evidence](evidence/) · [Method and results](evidence/RESULTS.md) · [Rerun it](evidence/README.md#rerun) · [Independent reproduction](evidence/reproduction-2026-12-21/comparison.md)

<details markdown="1">
<summary>Current · ASSAY-2026-0010 · How we checked</summary>

- **Reported by** [@Luap2003](https://github.com/Luap2003) in [googleapis/mcp-toolbox#3987](https://github.com/googleapis/mcp-toolbox/issues/3987): an Oracle tool with `readOnly: true` ran and committed `UPDATE`, `INSERT` and `DELETE`. **Fixed by** [@wangauone](https://github.com/wangauone) in [pull request #4547](https://github.com/googleapis/mcp-toolbox/pull/4547), first shipped in v1.20.0. The issue is still open.
- **Method fixed** in [RESULTS.md](evidence/RESULTS.md) when the first run was written up (chalkbadger's private working repository, pull request #84, December 21, 2026), before the independent reproduction. It wasn't fixed before the first run.
- **Tested** December 21, 2026: the maker's unit tests from the fix, `internal/sources/oracle/oracle_test.go` at [`b3b7964`](https://github.com/googleapis/mcp-toolbox/blob/b3b79642d86fea770566072436de51173ee1bd63/internal/sources/oracle/oracle_test.go), unchanged, with a fake database driver, 3 runs on each release. v1.21.0: 9 of 9 passed, every run.
- **[Shown it can fail](evidence/run-on-v1.19.0.txt):** on v1.19.0 the same tests gave 4 passed, 3 failed and 2 that call functions v1.19.0 doesn't have. The reported route failed: `RunSQL(readOnly=true, "DELETE FROM users WHERE id = '1'") succeeded, expected error`.
- **Spot checks** on v1.21.0 ([output](evidence/spotcheck-on-v1.21.0.txt)): the report's `UPDATE` and `SELECT … FOR UPDATE` were rejected; the control `DELETE` was rejected and the control `SELECT` was allowed. The spot check can't run on v1.19.0, which has no read-only check to call.
- **Reproduced by** a separate chalkbadger agent on a fresh computer, from the written steps, before opening our outputs: every test verdict and every v1.21.0 spot check matched ([comparison](evidence/reproduction-2026-12-21/comparison.md)). On v1.19.0 the order of three failure lines inside one test varied between runs; the verdicts didn't. The gaps it listed in our written steps are [below](#gaps-the-reproduction-found).
- **[Log](history.md)** · 0 open challenges · 0 accepted · [Search GitHub](https://github.com/search?q=%22ASSAY-2026-0010%22&type=issues)

Nobody paid for this assay. Google didn't take part. During the alpha, chalkbadger decides challenges.

**Disclosures** ([our policy](../../RULES.md#conflicts-of-interest)):

- **Ties to the maker:** Nobody who worked on this test, and nobody in their households, holds shares in Google or its direct competitors. We plan to offer paid testing, so Google could become a customer.
- **AI models:** Claude, made by Anthropic, ran and repeated this test. Google competes with Anthropic and has invested in it.

</details>

## Where the check ends

- **Forms not tested.** The check accepts a single `SELECT` or `WITH` query without `FOR UPDATE` and runs it in a read-only transaction. We didn't test queries that read but call code that writes, such as a database function, or forms the maker's tests don't cover.
- **Not a live database.** The maker's tests and ours use a fake driver. The pull request's integration tests need a running Oracle and weren't run, and we didn't run the release binary end to end.
- **Oracle only.** Other Toolbox sources weren't tested. The generic `mysql` source has no read-only mode at all in v1.21.0 ([#4214](https://github.com/googleapis/mcp-toolbox/issues/4214), checked by reading the source only).
- **Older releases.** v1.19.0 and earlier have no check: `readOnly` only chose which Go function sent the statement. See the resolved warning [CBW-2026-0007](https://chalkbadger.com/#warnings/CBW-2026-0007).

### Gaps the reproduction found

The [independent tester](evidence/reproduction-2026-12-21/comparison.md#gaps-in-the-written-steps) listed these gaps in our written steps. Its [commands](evidence/reproduction-2026-12-21/commands.md) fill them, and the [rerun steps](evidence/README.md#rerun) now include them.

1. No spot check for the release before the fix, so the two writes from #3987 being *accepted* on v1.19.0 is shown only by the maker's `DELETE` test.
2. The spot check's command and run count weren't written.
3. Where to place the test file and the stub, and setting `GOTOOLCHAIN=local`, weren't written.
4. "All 3 runs identical" holds for verdicts, not for the raw v1.19.0 output.
5. Toolbox ships release binaries, not a registry package. Both binaries were hash-checked, but the tests run on the tagged source.
6. Method and results share one file, so the expected counts are visible while reading the method.

<details markdown="1">
<summary>Why the badge says “read-only check rejects matching writes”</summary>

Toolbox's docs ([read-only.md at v1.21.0, line 119](https://github.com/googleapis/mcp-toolbox/blob/546b0a379687e9128fd5016205992b290969e7cf/docs/en/documentation/configuration/security/read-only.md#L119)):

> Setting `readOnly: true` on the underlying database source establishes defense-in-depth: even if a query template is modified or complex parameters are introduced, the database connection strictly prohibits writes.

That's broader than what we tested. We tested the server's check on the reported writes and the forms in the maker's tests, not every way a query could write, and not the database connection. A check on the text of a query is a [pattern claim](../../RULES.md#boundary-claims-and-pattern-claims), so the badge names what it rejects: matching writes.

</details>

## Are you the maker?

[Why we tested your tool](https://chalkbadger.com/#about). We'd welcome your review of these results: what we got wrong, what we missed, and what your users would most want tested next. [Open a review issue](https://github.com/chalkbadger/assay/issues/new?title=ASSAY-2026-0010%20review) or email mike@chalkbadger.com. Accepted corrections go in the [log](history.md).

You can also claim this badge for your README. Place it next to the feature it covers, as [Showing your badge](../../RULES.md#showing-your-badge) describes:

<!-- use-this-badge: made by scripts/badges.py -->
<div class="cb-use-badge" markdown="1">

**Use this badge**

[![Assay · read-only check rejects matching writes · mcp-toolbox v1.21.0 · Oracle](../../badges/ASSAY-2026-0010.svg)](https://assay.chalkbadger.com/assays/ASSAY-2026-0010/)

Served by Assay itself, so it works without shields.io:

```markdown
[![Assay · read-only check rejects matching writes · mcp-toolbox v1.21.0 · Oracle](https://assay.chalkbadger.com/badges/ASSAY-2026-0010.svg)](https://assay.chalkbadger.com/assays/ASSAY-2026-0010/)
```

Or through shields.io:

```markdown
[![Assay · read-only check rejects matching writes · mcp-toolbox v1.21.0 · Oracle](https://img.shields.io/endpoint?url=https://assay.chalkbadger.com/badges/ASSAY-2026-0010.json)](https://assay.chalkbadger.com/assays/ASSAY-2026-0010/)
```

</div>
<!-- /use-this-badge -->

[History](history.md) · [Challenge this result](https://github.com/chalkbadger/assay/issues/new?title=ASSAY-2026-0010%20challenge) with reproducible evidence · [Chalkboard](../../CHALKBOARD.md)

Please report security issues privately to chalkbadger through [Stay Safe’s private GitHub form](https://github.com/chalkbadger/stay-safe/security/advisories/new).
