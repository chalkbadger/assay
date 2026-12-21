# ASSAY-2026-0010 log

[Google MCP Toolbox for Databases v1.21.0](https://github.com/googleapis/mcp-toolbox/tree/546b0a379687e9128fd5016205992b290969e7cf) · [Oracle source with `readOnly: true`: the read-only check rejects the reported writes](index.md)

| Date | Type | From | Entry |
| --- | --- | --- | --- |
| 2026-12-21 | Tested | chalkbadger | v1.21.0 (tag `546b0a3`): the maker's unit tests from [pull request #4547](https://github.com/googleapis/mcp-toolbox/pull/4547) at `b3b7964`, unchanged, 3 runs: 9 of 9 passed every run. Spot checks: the `UPDATE` and `SELECT … FOR UPDATE` from [#3987](https://github.com/googleapis/mcp-toolbox/issues/3987) rejected, control `DELETE` rejected, control `SELECT` allowed. Shown it can fail: on v1.19.0 (tag `e396fc7`, the last release before the fix), 4 passed, 3 failed and 2 call functions v1.19.0 doesn't have; a `DELETE` through a readOnly tool went through. Fake database driver, not a live Oracle. [Results](evidence/RESULTS.md) |
| 2026-12-21 | Plan fixed | chalkbadger | The method in [RESULTS.md](evidence/RESULTS.md), fixed when the first run was written up (chalkbadger's private working repository, pull request #84), before the independent reproduction. It was written after the first run, not before it. |
| 2026-12-21 | Reproduction | Separate chalkbadger agent | Rerun from the written steps on a fresh computer, Go 1.27.5, before opening our outputs: every test verdict and every v1.21.0 spot check matched; on v1.19.0 three failure lines inside one test came out in a different order in two runs. It listed six gaps in the written steps, now on the assay page and filled in the rerun steps. [Comparison](evidence/reproduction-2026-12-21/comparison.md) |
| 2026-12-21 | Issued | chalkbadger | [Current](index.md), as a pattern claim (blue badge): “read-only check rejects matching writes · mcp-toolbox v1.21.0 · Oracle”. The fixed release resolves warning [CBW-2026-0007](https://chalkbadger.com/#warnings/CBW-2026-0007). |

The evidence folder is a copy of chalkbadger's private working folder for this claim at commit `5f2211a`, unchanged, plus a [README](evidence/README.md) with the rerun steps.

[Search for this ID](https://github.com/search?q=%22ASSAY-2026-0010%22&type=issues) · [Challenge the result](https://github.com/chalkbadger/assay/issues/new?title=ASSAY-2026-0010%20challenge)

Report security issues privately to chalkbadger through [Stay Safe’s private GitHub form](https://github.com/chalkbadger/stay-safe/security/advisories/new).
