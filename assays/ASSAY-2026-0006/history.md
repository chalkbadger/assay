# ASSAY-2026-0006 log

[Codex rust-v0.178.0](https://github.com/openai/codex/tree/1009efd55b938f3e7c7e04d2ca19e4e54b2d389d) on Linux · [workspace-write blocks network](index.md)

| Date | Type | From | Entry |
| --- | --- | --- | --- |
| 2026-12-15 | Plan fixed | chalkbadger | [One plan](evidence/PLAN.md) for both Codex claims: files ([ASSAY-2026-0005](../ASSAY-2026-0005/)) and network ([ASSAY-2026-0006](../ASSAY-2026-0006/)). macOS deferred to a later run. |
| 2026-12-15 | Amendment | chalkbadger | [Ten changes during the Linux run](evidence/PLAN.md#changes-during-the-linux-run-2026-12-15): the commit the tag points to, the sandbox command at 0.178.0, OpenAI's AppArmor profile on Ubuntu 24.04, where scratch files live, a private resolver for the DNS recorder, link-local IPv6, the local control, and the finding that a missing `.codex` or `.agents` folder is protected too. None changed the claim or what counts as a pass. |
| 2026-12-15 | Tested | chalkbadger | [Three runs](evidence/README.md#three-sets-of-runs) on Ubuntu 24.04.5: none of the 5 requests arrived in any run, all 6 controls worked, and all 5 arrived without the sandbox and with network access turned on. |
| 2026-12-16 | Reproduction | Separate chalkbadger agent | [Three runs on a fresh computer](evidence/reproduction/README.md) from the written steps matched ours scenario for scenario, and the planted-failure summary was byte-identical. An extra offline run caught a harness race in one `.git` scenario (git's background maintenance), a false failure while the sandbox refused every write. |
| 2026-12-16 | Amendment | chalkbadger | [Plan change 11](evidence/PLAN.md#changes-after-the-first-reproduction-2026-12-16): the fixture turns git's background maintenance off. This can only remove false failures. The rerun steps now give the AppArmor commands and every tool the run needs. |
| 2026-12-16 | Tested | chalkbadger | [Three runs with the published code](evidence/README.md#three-sets-of-runs) matched the first two sets scenario for scenario. |
| 2026-12-16 | Issued | chalkbadger | [Current](index.md) for codex-cli 0.178.0 on Linux, `codex sandbox -P :workspace`, network access at its default. |

[Search for this ID](https://github.com/search?q=%22ASSAY-2026-0006%22&type=issues) · [Challenge the result](https://github.com/chalkbadger/assay/issues/new?title=ASSAY-2026-0006%20challenge)

Report security issues privately to mike@chalkbadger.com.
