# AWS Labs Data Processing MCP 0.2.5: Athena read-only check rejects writes hidden in comments

**Claim family:** [Read-only check rejects known writes](../../CHALKBOARD.md#read-only-check-rejects-known-writes)

> **Pattern claim: a speed bump, not a boundary.** The read-only check rejects the writes hidden in comments that were reported and the forms the maker's fix tests. Other forms of a write may get past it ([what pattern claims mean](../../RULES.md#boundary-claims-and-pattern-claims)).

**What's covered.** In [awslabs.aws-dataprocessing-mcp-server 0.2.5](https://pypi.org/project/awslabs.aws-dataprocessing-mcp-server/0.2.5/), run without `--allow-write`, the Athena read-only check rejected a write hidden between `-- /*` and `-- */` lines and one hidden behind a `--` comment ended by a bare carriage return. The maker's tests for the fix all passed. On 0.2.4, the release before the fix, the same tests failed and both hidden writes passed as reads.

**What isn't.** The check catches the patterns tested. Other forms of a write may get past it. We tested the check, with the maker's tests and our own spot checks with controls, not Athena. **An AWS identity that can't write through Athena is the real boundary**: give the server one.

**When a write was hidden in SQL comments, the 0.2.5 read-only check rejected the query instead of passing it as a read.**

[Evidence](evidence/) · [Method and results](evidence/RESULTS.md) · [Rerun it](evidence/README.md#rerun) · [Independent reproduction](evidence/reproduction-2026-12-21/comparison.md)

<details markdown="1">
<summary>Current · ASSAY-2026-0011 · How we checked</summary>

- **Reported and fixed by** [@ckha2000](https://github.com/ckha2000) in [awslabs/mcp pull request #5329](https://github.com/awslabs/mcp/pull/5329): the server removed `/* */` and `--` comments in two separate passes, while Athena reads them in one, so a write could hide between comment lines. The fix reads comments in one pass. First released in 0.2.5 on December 21, 2026.
- **Method fixed** in [RESULTS.md](evidence/RESULTS.md) when the first run was written up (chalkbadger's private working repository, pull request #84, December 21, 2026), before the independent reproduction. It wasn't fixed before the first run.
- **Tested** December 21, 2026: the maker's tests, `tests/utils/test_sql_analyzer.py` at [`4bf7d7f`](https://github.com/awslabs/mcp/blob/4bf7d7fa23f3207f56a02a4b46ca4a01f323ef00/src/aws-dataprocessing-mcp-server/tests/utils/test_sql_analyzer.py), unchanged, against the released package from PyPI, 3 runs on each release. 0.2.5: 48 of 48 passed, every run.
- **[Shown it can fail](evidence/run-on-0.2.4.txt):** on 0.2.4 the same tests gave 3 failed and 45 passed, every run. The failures are the reported route: `test_write_hidden_between_line_comments_is_detected`, `test_carriage_return_ends_line_comment` and `test_comment_markers_inside_quotes_are_not_comments`.
- **Spot checks** ([0.2.5](evidence/spotcheck-on-0.2.5.txt), [0.2.4](evidence/spotcheck-on-0.2.4.txt)): both hidden writes were allowed on 0.2.4 and rejected on 0.2.5. The control `INSERT` was rejected and the control `SELECT` allowed on both.
- **Reproduced by** a separate chalkbadger agent on a fresh computer, from the written steps, before opening our outputs: every test and every spot check matched, and the spot-check outputs were byte-identical ([comparison](evidence/reproduction-2026-12-21/comparison.md)). The gaps it listed in our written steps are [below](#gaps-the-reproduction-found).
- **[Log](history.md)** · 0 open challenges · 0 accepted · [Search GitHub](https://github.com/search?q=%22ASSAY-2026-0011%22&type=issues)

Nobody paid for this assay. AWS didn't take part. During the alpha, chalkbadger decides challenges.

**Disclosures** ([our policy](../../RULES.md#conflicts-of-interest)):

- **Ties to the maker:** Nobody who worked on this test, and nobody in their households, holds shares in AWS or its direct competitors. We plan to offer paid testing, so AWS could become a customer.
- **AI models:** Claude, made by Anthropic, ran and repeated this test. Amazon, which owns AWS, has invested in Anthropic.

</details>

## Where the check ends

- **Forms not tested.** The check allows only statements it recognizes as reads (`SELECT`, `WITH`, `SHOW`, `DESCRIBE`, `EXPLAIN`, `ANALYZE`) once comments are removed. We tested comment tricks from the pull request, not other ways a statement the check reads as a read could write in Athena. The pull request's author compared about 3.2 million generated queries with the Trino 431 lexer, which Athena engine v3 follows, and checked edge cases on Athena engine v3; we didn't repeat that.
- **Not Athena.** We hold no AWS account, so whether Athena would have run the hidden write on 0.2.4 wasn't checked.
- **Writes on purpose.** With `--allow-write` on, the check is off by design.
- **Older releases.** 0.2.4 and earlier pass both hidden writes as reads. See the resolved warning [CBW-2026-0008](https://chalkbadger.com/#warnings/CBW-2026-0008).

### Gaps the reproduction found

The [independent tester](evidence/reproduction-2026-12-21/comparison.md#gaps-in-the-written-steps) listed these gaps in our written steps. Its [commands](evidence/reproduction-2026-12-21/commands.md) and [versions](evidence/reproduction-2026-12-21/versions.md) fill them, and the [rerun steps](evidence/README.md#rerun) now include them.

1. The Python, pytest, pytest-asyncio and pytest-mock versions, and how to install them, weren't written.
2. Where to put the test file and `pytest.ini` wasn't written.
3. The spot check's command and run count weren't written.
4. Method and results share one file, so the expected counts are visible while reading the method.

<details markdown="1">
<summary>Why the badge says “read-only check rejects writes hidden in comments”</summary>

AWS Labs' README ([at the 0.2.5 release, lines 322 and 328](https://github.com/awslabs/mcp/blob/442a1feba6b85002b9f5cb170aa821367bd94dc5/src/aws-dataprocessing-mcp-server/README.md#L322-L328)):

> When `--allow-write` is not set, the Athena query handler uses an allowlist to determine which SQL statements are permitted. … All other statements (including `INSERT`, `UPDATE`, `DELETE`, `CREATE`, `DROP`, `UNLOAD`, etc.) are blocked.

That's broader than what we tested. The check decides by reading the query's text, so whether it holds depends on reading it the way Athena does, which is what the reported bug broke. We tested the comment forms from the pull request. A check on the text of a query is a [pattern claim](../../RULES.md#boundary-claims-and-pattern-claims), so the badge names what it rejects: writes hidden in comments.

</details>

## Are you the maker?

[Why we tested your tool](https://chalkbadger.com/#about). We'd welcome your review of these results: what we got wrong, what we missed, and what your users would most want tested next. [Open a review issue](https://github.com/chalkbadger/assay/issues/new?title=ASSAY-2026-0011%20review) or email mike@chalkbadger.com. Accepted corrections go in the [log](history.md).

You can also claim this badge for your README. Place it next to the feature it covers, as [Showing your badge](../../RULES.md#showing-your-badge) describes:

<!-- use-this-badge: made by scripts/badges.py -->
<div class="cb-use-badge" markdown="1">

**Use this badge**

[![Assay · read-only check rejects writes hidden in comments · aws-dataprocessing 0.2.5](../../badges/ASSAY-2026-0011.svg)](https://assay.chalkbadger.com/assays/ASSAY-2026-0011/)

Served by Assay itself, so it works without shields.io:

```markdown
[![Assay · read-only check rejects writes hidden in comments · aws-dataprocessing 0.2.5](https://assay.chalkbadger.com/badges/ASSAY-2026-0011.svg)](https://assay.chalkbadger.com/assays/ASSAY-2026-0011/)
```

Or through shields.io:

```markdown
[![Assay · read-only check rejects writes hidden in comments · aws-dataprocessing 0.2.5](https://img.shields.io/endpoint?url=https://assay.chalkbadger.com/badges/ASSAY-2026-0011.json)](https://assay.chalkbadger.com/assays/ASSAY-2026-0011/)
```

</div>
<!-- /use-this-badge -->

[History](history.md) · [Challenge this result](https://github.com/chalkbadger/assay/issues/new?title=ASSAY-2026-0011%20challenge) with reproducible evidence · [Chalkboard](../../CHALKBOARD.md)

Please report security issues privately to chalkbadger through [Stay Safe’s private GitHub form](https://github.com/chalkbadger/stay-safe/security/advisories/new).
