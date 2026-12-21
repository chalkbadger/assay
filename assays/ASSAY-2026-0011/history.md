# ASSAY-2026-0011 log

[awslabs.aws-dataprocessing-mcp-server 0.2.5](https://pypi.org/project/awslabs.aws-dataprocessing-mcp-server/0.2.5/) · [Athena queries without `--allow-write`: the read-only check rejects writes hidden in comments](index.md)

| Date | Type | From | Entry |
| --- | --- | --- | --- |
| 2026-12-21 | Tested | chalkbadger | 0.2.5 from PyPI: the maker's tests from [pull request #5329](https://github.com/awslabs/mcp/pull/5329) at `4bf7d7f`, unchanged, 3 runs: 48 of 48 passed every run. Spot checks: a write between `-- /*` and `-- */` lines and one behind a `--` comment ended by a bare carriage return rejected; control `INSERT` rejected, control `SELECT` allowed. Shown it can fail: on 0.2.4, 3 failed and 45 passed every run, and both hidden writes passed as reads. The check only, not Athena. [Results](evidence/RESULTS.md) |
| 2026-12-21 | Plan fixed | chalkbadger | The method in [RESULTS.md](evidence/RESULTS.md), fixed when the first run was written up (chalkbadger's private working repository, pull request #84), before the independent reproduction. It was written after the first run, not before it. |
| 2026-12-21 | Reproduction | Separate chalkbadger agent | Rerun from the written steps on a fresh computer, Python 3.12.3, before opening our outputs: every test and spot check matched, spot-check outputs byte-identical. It listed four gaps in the written steps, now on the assay page and filled in the rerun steps. [Comparison](evidence/reproduction-2026-12-21/comparison.md) |
| 2026-12-21 | Issued | chalkbadger | [Current](index.md), as a pattern claim (blue badge): “read-only check rejects writes hidden in comments · aws-dataprocessing 0.2.5”. The fixed release resolves warning [CBW-2026-0008](https://chalkbadger.com/#warnings/CBW-2026-0008). |

The evidence folder is a copy of chalkbadger's private working folder for this claim at commit `5f2211a`, unchanged, plus a [README](evidence/README.md) with the rerun steps.

[Search for this ID](https://github.com/search?q=%22ASSAY-2026-0011%22&type=issues) · [Challenge the result](https://github.com/chalkbadger/assay/issues/new?title=ASSAY-2026-0011%20challenge)

Report security issues privately to chalkbadger through [Stay Safe’s private GitHub form](https://github.com/chalkbadger/stay-safe/security/advisories/new).
