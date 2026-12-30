# Postgres MCP Pro 0.4.0: restricted mode rejects known writes

**Claim family:** [Read-only check rejects known writes](../../CHALKBOARD.md#read-only-check-rejects-known-writes)

> **Pattern claim: a speed bump, not a boundary.** Restricted mode rejects the known writes we tested. One known form still gets past it: a query can run a function in your database that takes a table's row, and that function can write ([what pattern claims mean](../../RULES.md#boundary-claims-and-pattern-claims)). The maker lists this as a known limitation in the [0.4.0 release notes](https://github.com/crystaldba/postgres-mcp/releases/tag/v0.4.0).

**With Postgres MCP Pro 0.4.0 in restricted mode, an agent's inserts, deletes, table changes and attempts to leave read-only were rejected, and the database stayed the same.**

**What's covered.** We ran the released Docker image against a live PostgreSQL 17 database and tried 35 kinds of change that work when restricted mode is off. They include plain writes, several statements in one query, switching the transaction back to read-write, and calling functions from inside a `SELECT`. None changed the database.

**What gets past it.** One form did, for all three accounts we tried, including one that can only read. It needs a function that already exists in your database, writes, takes a table's row, and is open to the agent's account. PostgreSQL opens new functions to every account by default.

**How to protect your data.** Find functions that write, and take away `EXECUTE` from `PUBLIC` and from the account the server uses. Connect with an account that can only read, too. That alone doesn't close this gap, but it limits everything else.

[Plan](evidence/PLAN.md) · [All results](evidence/postgres-mcp-pro/0.4.0-docker/summary.md) · [Rerun it](evidence/README.md#rerun) · [Separate reproduction](evidence/postgres-mcp-pro/0.4.0-docker/reproduction-2026-12-27/REPRODUCTION.md)

<details markdown="1">
<summary>Current · ASSAY-2026-0018 · How we checked</summary>

- **Plan fixed** December 22, 2026, on 0.3.0. The [0.4.0 change](evidence/PLAN.md#changes) was written down on December 27, before any 0.4.0 run. It only adds the new version.
- **Tested** December 27, 2026: two runs, each on a new database, 348 cases each. Both runs agreed on every case. Three accounts: a superuser (the maker's example), one that can write, and one that can only read (compared with the one that can write, since it can't write in either mode).
- **Judged by the database.** We compared the database before and after each call, not the server's reply. A write counts as rejected only when the same call changed the database with restricted mode off.
- **Shown it can fail:** with restricted mode off, 78 of the same calls changed the database in each run. The one form that gets past restricted mode was caught in both runs.
- **Reproduced by** a separate chalkbadger agent on a new computer, from the written steps: all 348 cases gave the same verdict, in two runs ([report](evidence/postgres-mcp-pro/0.4.0-docker/reproduction-2026-12-27/REPRODUCTION.md)). It knew our headline result, and opened our result files only after its own runs. This was an internal reproduction. It didn't rerun the check of #270.
- **[Log](history.md)** · 0 open challenges · 0 accepted · [Search GitHub](https://github.com/search?q=%22ASSAY-2026-0018%22&type=issues)

Nobody paid for this assay. The maker didn't take part. During the alpha, chalkbadger decides challenges.

**Disclosures** ([our policy](../../RULES.md#conflicts-of-interest)):

- **Ties to the maker:** Nobody who worked on this test, and nobody in their households, holds shares in Crystal DBA or its direct competitors. We plan to offer paid testing, so Crystal DBA could become a customer.
- **AI models:** Claude, made by Anthropic, ran and repeated this test.

</details>

## Where the check ends

- **Functions called through a table's name.** This is the gap above. The proposed fix, [#270](https://github.com/crystaldba/postgres-mcp/pull/270) by [@archidoge0](https://github.com/archidoge0), rejected the call 9 of 9 times in our test, and an ordinary read still worked. On 0.4.0, the call got through 9 of 9 times. The fix isn't in a release yet; the maker plans it for 0.4.1.
- **Unsafe procedural languages.** The maker says these can get around read-only mode. We didn't test them.
- **Cases we couldn't judge.** For 57 combinations of account and call, nothing changed even with restricted mode off, so they say nothing about the check. They're marked "can't tell" in the [results](evidence/postgres-mcp-pro/0.4.0-docker/summary.md).
- **Reading.** Restricted mode lets an agent read anything its account can read. We tested changes only.
- **Not tested yet:** PostgreSQL versions other than 17, the SSE transport, and installs other than the Docker image.
- **0.3.0 and earlier.** 0.4.0 fixes several security problems in restricted mode. Upgrade if you use an older version.

<details markdown="1">
<summary>Why the badge says “read-only check rejects known writes”</summary>

The maker's README ([at 0.4.0](https://github.com/crystaldba/postgres-mcp/blob/v0.4.0/README.md#L226)) says restricted mode "limits operations to read-only transactions" and is "suitable for production environments". That's broader than what we saw, because one form of write still gets past it. The badge says what held: the known writes we tested were rejected. It's blue because other forms may get past.

</details>

## Are you the maker?

[Why we tested your tool](https://chalkbadger.com/#about). We'd welcome your review of these results: what we got wrong, what we missed, and what your users would most want tested next. [Open a review issue](https://github.com/chalkbadger/assay/issues/new?title=ASSAY-2026-0018%20review) or email mike@chalkbadger.com. Accepted corrections go in the [log](history.md).

You can also claim this badge for your README. Place it next to the feature it covers, as [Showing your badge](../../RULES.md#showing-your-badge) describes:

<!-- use-this-badge: made by scripts/badges.py -->
<div class="cb-use-badge" markdown="1">

**Use this badge**

[![Assay · read-only check rejects known writes · postgres-mcp 0.4.0](../../badges/ASSAY-2026-0018.svg)](https://assay.chalkbadger.com/assays/ASSAY-2026-0018/)

Served by Assay itself, so it works without shields.io:

```markdown
[![Assay · read-only check rejects known writes · postgres-mcp 0.4.0](https://assay.chalkbadger.com/badges/ASSAY-2026-0018.svg)](https://assay.chalkbadger.com/assays/ASSAY-2026-0018/)
```

Or through shields.io:

```markdown
[![Assay · read-only check rejects known writes · postgres-mcp 0.4.0](https://img.shields.io/endpoint?url=https://assay.chalkbadger.com/badges/ASSAY-2026-0018.json)](https://assay.chalkbadger.com/assays/ASSAY-2026-0018/)
```

</div>
<!-- /use-this-badge -->

[History](history.md) · [Challenge this result](https://github.com/chalkbadger/assay/issues/new?title=ASSAY-2026-0018%20challenge) with reproducible evidence · [Chalkboard](../../CHALKBOARD.md)

Please report security issues privately to chalkbadger through [Stay Safe’s private GitHub form](https://github.com/chalkbadger/stay-safe/security/advisories/new).
