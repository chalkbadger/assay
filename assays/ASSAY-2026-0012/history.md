# ASSAY-2026-0012 log

[awslabs.mysql-mcp-server 1.1.8](https://pypi.org/project/awslabs.mysql-mcp-server/1.1.8/) · [Read-only mode with MariaDB: the read-only checks reject writes inside `/*M! … */` comments](index.md)

| Date | Type | From | Entry |
| --- | --- | --- | --- |
| 2026-12-21 | Tested | chalkbadger | 1.1.8 from PyPI: the maker's three changed test files from [pull request #5331](https://github.com/awslabs/mcp/pull/5331) at `319b2d7`, unchanged, 3 runs: 559 of 559 passed every run. Spot checks: `/*M! DROP TABLE orders */` and `/*M! DELETE FROM orders WHERE id = 3 */` rejected; control `DELETE` rejected, control `SELECT` allowed. Shown it can fail: on 1.1.7, 27 failed and 532 passed every run (16 on the reported route), and both `/*M!` writes passed as empty statements. The checks only, with mocks, not a live MySQL or MariaDB. [Results](evidence/RESULTS.md) |
| 2026-12-21 | Plan fixed | chalkbadger | The method in [RESULTS.md](evidence/RESULTS.md), fixed when the first run was written up (chalkbadger's private working repository, pull request #84), before the independent reproduction. It was written after the first run, not before it. |
| 2026-12-21 | Reproduction | Separate chalkbadger agent | Rerun from the written steps on a fresh computer, Python 3.12.3, before opening our outputs: every test and spot check matched, spot-check outputs byte-identical. It listed five gaps in the written steps, now on the assay page and filled in the rerun steps. [Comparison](evidence/reproduction-2026-12-21/comparison.md) |
| 2026-12-21 | Issued | chalkbadger | [Current](index.md), as a pattern claim (blue badge): “read-only check rejects MariaDB /*M! writes · aws-mysql 1.1.8”. The fixed release resolves warning [CBW-2026-0009](https://chalkbadger.com/#warnings/CBW-2026-0009). |

The evidence folder is a copy of chalkbadger's private working folder for this claim at commit `5f2211a`, unchanged, plus a [README](evidence/README.md) with the rerun steps.

[Search for this ID](https://github.com/search?q=%22ASSAY-2026-0012%22&type=issues) · [Challenge the result](https://github.com/chalkbadger/assay/issues/new?title=ASSAY-2026-0012%20challenge)

Report security issues privately to chalkbadger through [Stay Safe’s private GitHub form](https://github.com/chalkbadger/stay-safe/security/advisories/new).
