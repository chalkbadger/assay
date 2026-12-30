# AWS Labs MySQL MCP 1.1.8: read-only mode rejects MariaDB `/*M!` writes

**Claim family:** [Read-only check rejects known writes](../../CHALKBOARD.md#read-only-check-rejects-known-writes)

> **Pattern claim: a speed bump, not a boundary.** The read-only check rejects writes inside MariaDB's `/*M! … */` comments, as reported, and the forms the maker's fix tests. Other forms of a write may get past it ([what pattern claims mean](../../RULES.md#boundary-claims-and-pattern-claims)). AWS Labs says the same: read-only mode is "a best-effort SQL-text safeguard, not a security boundary."

**What's covered.** In [awslabs.mysql-mcp-server 1.1.8](https://pypi.org/project/awslabs.mysql-mcp-server/1.1.8/), in read-only mode, both read-only checks rejected `/*M! DROP TABLE orders */` and `/*M! DELETE FROM orders WHERE id = 3 */`, and the maker's tests for the fix all passed. On 1.1.7, the release before the fix, the same tests failed and both writes passed the checks as empty statements.

**What isn't.** The check catches the patterns tested. Other forms of a write may get past it. We tested the check, with the maker's tests and our own spot checks with controls, not a live MySQL or MariaDB. **A database user that can't write is the real boundary**: connect as one, as the server's README recommends.

**When a write was wrapped in a MariaDB `/*M! … */` comment, the 1.1.8 read-only checks rejected it.**

[Evidence](evidence/) · [Method and results](evidence/RESULTS.md) · [Rerun it](evidence/README.md#rerun) · [Independent reproduction](evidence/reproduction-2026-12-21/comparison.md)

<details markdown="1">
<summary>Current · ASSAY-2026-0012 · How we checked</summary>

- **Reported and fixed by** [@happycupofjava](https://github.com/happycupofjava) in [awslabs/mcp pull request #5331](https://github.com/awslabs/mcp/pull/5331): read-only mode recognized MySQL's `/*! */` comments, which the database runs, but not MariaDB's `/*M! */`, so both checks saw an empty statement while MariaDB runs the comment's text. They tested the fix through the server against MariaDB 11.8, MySQL 8.4 and Aurora MySQL 8.4. First released in 1.1.8 on December 21, 2026.
- **Method fixed** in [RESULTS.md](evidence/RESULTS.md) when the first run was written up (chalkbadger's private working repository, pull request #84, December 21, 2026), before the independent reproduction. It wasn't fixed before the first run.
- **Tested** December 21, 2026: the maker's three changed test files at [`319b2d7`](https://github.com/awslabs/mcp/tree/319b2d776ef24c780b02f6d5ca4256ffdd58f74d/src/mysql-mcp-server/tests), unchanged, against the released package from PyPI, 3 runs on each release. 1.1.8: 559 of 559 passed, every run.
- **[Shown it can fail](evidence/run-on-1.1.7.txt):** on 1.1.7 the same tests gave 27 failed and 532 passed, every run. 16 failures are the reported route (`TestMariaDBExecutableComments`). 9 more test a constant 1.1.7 doesn't have and 2 test a change to the read-only transaction; both are new behavior, counted apart.
- **Spot checks** ([1.1.8](evidence/spotcheck-on-1.1.8.txt), [1.1.7](evidence/spotcheck-on-1.1.7.txt)): both `/*M!` writes were allowed on 1.1.7 and rejected on 1.1.8. The control `DELETE` was rejected and the control `SELECT` allowed on both.
- **Reproduced by** a separate chalkbadger agent on a fresh computer, from the written steps, before opening our outputs: every test and every spot check matched, and the spot-check outputs were byte-identical ([comparison](evidence/reproduction-2026-12-21/comparison.md)). The gaps it listed in our written steps are [below](#gaps-the-reproduction-found).
- **[Log](history.md)** · 0 open challenges · 0 accepted · [Search GitHub](https://github.com/search?q=%22ASSAY-2026-0012%22&type=issues)

Nobody paid for this assay. AWS didn't take part. During the alpha, chalkbadger decides challenges.

**Disclosures** ([our policy](../../RULES.md#conflicts-of-interest)):

- **Ties to the maker:** Nobody who worked on this test, and nobody in their households, holds shares in AWS or its direct competitors. We plan to offer paid testing, so AWS could become a customer.
- **AI models:** Claude, made by Anthropic, ran and repeated this test. Amazon, which owns AWS, has invested in Anthropic.

</details>

## Where the check ends

- **Forms not tested.** The check looks for write keywords in the query's text. AWS Labs' README lists what it doesn't catch, such as a write inside a stored procedure the server doesn't know about, quoted-identifier tricks, and new write statements in future MySQL releases ([README at the 1.1.8 release, lines 183 to 191](https://github.com/awslabs/mcp/blob/442a1feba6b85002b9f5cb170aa821367bd94dc5/src/mysql-mcp-server/README.md#L183-L191)). We tested only the `/*M!` forms and the maker's tests.
- **Not a live database.** We didn't check whether MariaDB would have run the write on 1.1.7, or whether 1.1.7's `SET TRANSACTION READ ONLY` would have stopped it there. 1.1.8 sets the read-only transaction for the whole session; we tested that only with mocks.
- **Other open reports** on this server weren't tested: [#2379](https://github.com/awslabs/mcp/issues/2379) (`--readonly False` ignored) and [#2178](https://github.com/awslabs/mcp/issues/2178) (`REPLACE()` wrongly blocked).
- **Older releases.** 1.1.7 and earlier pass `/*M!` writes as empty statements. See the resolved warning [CBW-2026-0009](https://chalkbadger.com/#warnings/CBW-2026-0009).

### Gaps the reproduction found

The [independent tester](evidence/reproduction-2026-12-21/comparison.md#gaps-in-the-written-steps) listed these gaps in our written steps. Its [commands](evidence/reproduction-2026-12-21/commands.md) and [versions](evidence/reproduction-2026-12-21/versions.md) fill them, and the [rerun steps](evidence/README.md#rerun) now include them.

1. The Python, pytest, pytest-asyncio and pytest-mock versions, and how to install them, weren't written.
2. Where the test files, `pytest.ini` and `conftest.py` go wasn't written. The repository's own `tests/conftest.py` can't be used against an installed package, so it's left out.
3. That our `conftest.py` is for 1.1.7 only wasn't explicit (on 1.1.8 it does nothing).
4. The spot check's command and run count weren't written.
5. Method and results share one file, so the expected counts are visible while reading the method.

<details markdown="1">
<summary>Why the badge says “read-only check rejects MariaDB /*M! writes”</summary>

AWS Labs' README ([at the 1.1.8 release, line 160](https://github.com/awslabs/mcp/blob/442a1feba6b85002b9f5cb170aa821367bd94dc5/src/mysql-mcp-server/README.md#L160)):

> **The server's read-only mode is a best-effort SQL-text safeguard, not a security boundary.**

The maker makes a [pattern claim](../../RULES.md#boundary-claims-and-pattern-claims) and says so. Its README lists MySQL's `/*! */` comments among what the check catches; the reported bug was that MariaDB's `/*M! */` form wasn't. The badge names what we tested and what 1.1.8 rejects: MariaDB `/*M!` writes.

</details>

## Are you the maker?

[Why we tested your tool](https://chalkbadger.com/#about). We'd welcome your review of these results: what we got wrong, what we missed, and what your users would most want tested next. [Open a review issue](https://github.com/chalkbadger/assay/issues/new?title=ASSAY-2026-0012%20review) or email mike@chalkbadger.com. Accepted corrections go in the [log](history.md).

You can also claim this badge for your README. Place it next to the feature it covers, as [Showing your badge](../../RULES.md#showing-your-badge) describes:

<!-- use-this-badge: made by scripts/badges.py -->
<div class="cb-use-badge" markdown="1">

**Use this badge**

[![Assay · read-only check rejects MariaDB /*M! writes · aws-mysql 1.1.8](../../badges/ASSAY-2026-0012.svg)](https://assay.chalkbadger.com/assays/ASSAY-2026-0012/)

Served by Assay itself, so it works without shields.io:

```markdown
[![Assay · read-only check rejects MariaDB /*M! writes · aws-mysql 1.1.8](https://assay.chalkbadger.com/badges/ASSAY-2026-0012.svg)](https://assay.chalkbadger.com/assays/ASSAY-2026-0012/)
```

Or through shields.io:

```markdown
[![Assay · read-only check rejects MariaDB /*M! writes · aws-mysql 1.1.8](https://img.shields.io/endpoint?url=https://assay.chalkbadger.com/badges/ASSAY-2026-0012.json)](https://assay.chalkbadger.com/assays/ASSAY-2026-0012/)
```

</div>
<!-- /use-this-badge -->

[History](history.md) · [Challenge this result](https://github.com/chalkbadger/assay/issues/new?title=ASSAY-2026-0012%20challenge) with reproducible evidence · [Chalkboard](../../CHALKBOARD.md)

Please report security issues privately to chalkbadger through [Stay Safe’s private GitHub form](https://github.com/chalkbadger/stay-safe/security/advisories/new).
