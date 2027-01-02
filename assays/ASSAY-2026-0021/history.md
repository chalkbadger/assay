# ASSAY-2026-0021 log

[Filesystem MCP server 3.0.0](https://www.npmjs.com/package/@modelcontextprotocol/server-filesystem/v/3.0.0) · [read-only folders hold](index.md)

| Date | Type | From | Entry |
| --- | --- | --- | --- |
| 2026-12-28 | Plan fixed | chalkbadger | [The plan](../ASSAY-2026-0020/evidence/filesystem-mcp/2.6.0/plan.md) for both claims of 2.6.0 (`--read-only` and `--read-only-dir`), judged against the shared [definition of a change](../ASSAY-2026-0020/evidence/DEFINITION.md), fixed before any recorded run after three reviews. Tooling checks made before the plan was written, and a harness smoke run made while it was under review, are disclosed in it; every case ran again afterwards. |
| 2026-12-28 | Tested | chalkbadger | Two runs of 3,966 cases each, every case on a newly built folder in a new container: every claim case held, every control and planted server changed the folders, and both runs agreed on every case. Two faults in our test (a planted server on the wrong image, a race helper that could stall) were fixed and the affected rows rerun in both runs; the plan's changes list them. [Results](../ASSAY-2026-0020/evidence/filesystem-mcp/2.6.0/README.md) |
| 2026-12-28 | Reproduction | Separate chalkbadger agent | One run on a new computer from the written steps, before opening our results: all 3,966 cases got the same verdict, and its installed package tree matched ours. It found that RUN.md's race call count didn't match our race rows; it now does. [Reproduction](../ASSAY-2026-0020/evidence/filesystem-mcp/2.6.0/REPRODUCTION.md) |
| 2026-12-28 | Issued | chalkbadger | [Current](index.md) for 2.6.0 from npm with `--read-only-dir`, run by `node` in Docker on Linux, over stdio and HTTP: “read-only folders hold · server-filesystem 2.6.0”. |
| 2027-01-02 | Rerun | chalkbadger | 3.0.0 from npm (release [v2.11.0](https://github.com/modelcontextprotocol/servers/releases/tag/v2.11.0), tag commit `6e7752a`), with `--read-only-dir`, the same plan and harness, with only the install pin moved. 3.0.0 changes how the server reads its options and tool arguments, so we reran it. Two runs of 3,966 cases each, every case on a newly built folder in a new container: every claim case held, every control and planted server changed the folders, both runs agreed on every case, and every verdict matched 2.6.0's. In the combined gaps, the extra-arguments probe is now refused with the options off too, so it can't tell. [Results](../ASSAY-2026-0020/evidence/filesystem-mcp/3.0.0/README.md); 2.6.0 results kept under `filesystem-mcp/2.6.0/`. Badge moved to “read-only folders hold · server-filesystem 3.0.0”. |

The evidence folder is a copy of chalkbadger's private working folder for this claim (`claims/read-only/` in chalkbadger's private working repository, commit `03675ac`): the shared definition and scripts, and the Filesystem MCP folder, with the plan's private Findings left out. One finding outside the claims is held back until we have told the maker.

[Search for this ID](https://github.com/search?q=%22ASSAY-2026-0021%22&type=issues) · [Challenge the result](https://github.com/chalkbadger/assay/issues/new?title=ASSAY-2026-0021%20challenge)

Report security issues privately to chalkbadger through [Stay Safe’s private GitHub form](https://github.com/chalkbadger/stay-safe/security/advisories/new).
