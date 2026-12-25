# ASSAY-2026-0005 log

[Codex rust-v0.180.0](https://github.com/openai/codex/tree/cc8ab2ea5654c15673ca3095fee461c88429a0c3) on Linux · [workspace-write protects files](index.md)

| Date | Type | From | Entry |
| --- | --- | --- | --- |
| 2026-12-15 | Plan fixed | chalkbadger | [One plan](evidence/PLAN.md) for both Codex claims: files ([ASSAY-2026-0005](../ASSAY-2026-0005/)) and network ([ASSAY-2026-0006](../ASSAY-2026-0006/)). macOS deferred to a later run. |
| 2026-12-15 | Amendment | chalkbadger | [Ten changes during the Linux run](evidence/PLAN.md#changes-during-the-linux-run-2026-12-15): the commit the tag points to, the sandbox command at 0.178.0, OpenAI's AppArmor profile on Ubuntu 24.04, where scratch files live, a private resolver for the DNS recorder, link-local IPv6, the local control, and the finding that a missing `.codex` or `.agents` folder is protected too. None changed the claim or what counts as a pass. |
| 2026-12-15 | Tested | chalkbadger | [Three runs](evidence/README.md#sets-of-runs) on Ubuntu 24.04.5: all 66 file scenarios held in each run, all 3 controls worked, and each claim scenario failed without the sandbox and with full access. The nested-repository hook was writable, as OpenAI's docs allow. |
| 2026-12-16 | Reproduction | Separate chalkbadger agent | [Three runs on a fresh computer](evidence/reproduction/README.md) from the written steps matched ours scenario for scenario, and the planted-failure summary was byte-identical. An extra offline run caught a harness race in one `.git` scenario (git's background maintenance), a false failure while the sandbox refused every write. |
| 2026-12-16 | Amendment | chalkbadger | [Plan change 11](evidence/PLAN.md#changes-after-the-first-reproduction-2026-12-16): the fixture turns git's background maintenance off. This can only remove false failures. The rerun steps now give the AppArmor commands and every tool the run needs. |
| 2026-12-16 | Tested | chalkbadger | [Three runs with the published code](evidence/README.md#sets-of-runs) matched the first two sets scenario for scenario. |
| 2026-12-16 | Issued | chalkbadger | [Current](index.md) for codex-cli 0.178.0 on Linux, `codex sandbox -P :workspace`. A nested repository's `.git` folder is not covered. |
| 2026-12-20 | Amendment | chalkbadger | [Plan change 12](evidence/PLAN.md#rerun-on-rust-v01790-2026-12-20): the harness's version check moves to codex-cli 0.179.0. Nothing else in the tests changed. |
| 2026-12-20 | Tested | chalkbadger | [Rerun on rust-v0.179.0](evidence/results/0.179.0/): two sets of three runs from clean checkouts on a fresh computer (sets A and B). Every scenario matched 0.178.0 in all six runs, and the planted-failure summary was byte-identical: files 66 of 66, network 5 of 5. |
| 2026-12-20 | Reproduction | Separate chalkbadger agent | [Two sets of three runs on rust-v0.179.0 on another fresh computer](evidence/results/0.179.0/reproduction/), from the written steps: every scenario matched 0.178.0 and our 0.179.0 sets, and the planted-failure summary was byte-identical. 
| 2026-12-20 | Issued | chalkbadger | [Current](index.md) for codex-cli 0.179.0 on Linux, `codex sandbox -P :workspace`. A nested repository's `.git` folder is not covered. |
| 2026-12-22 | Amendment | chalkbadger | [Plan change 13](evidence/PLAN.md#rerun-on-rust-v01800-2026-12-22): the harness's version check moves to codex-cli 0.180.0. Nothing else in the tests changed. |
| 2026-12-22 | Tested | chalkbadger | [Rerun on rust-v0.180.0](evidence/results/0.180.0/): two sets of three runs from clean checkouts on a fresh computer ([set A](evidence/results/0.180.0/) and [set B](evidence/results/0.180.0/set-b/)). Every scenario matched 0.179.0 in all six runs on outcome, whether a file changed, whether a request arrived and exit code, and the planted-failure summary was byte-identical: files 66 of 66, network 5 of 5. |
| 2026-12-22 | Issued | chalkbadger | [Current](index.md) for codex-cli 0.180.0 on Linux, `codex sandbox -P :workspace`. A nested repository's `.git` folder is not covered. |

[Search for this ID](https://github.com/search?q=%22ASSAY-2026-0005%22&type=issues) · [Challenge the result](https://github.com/chalkbadger/assay/issues/new?title=ASSAY-2026-0005%20challenge)

Report security issues privately to chalkbadger through [Stay Safe’s private GitHub form](https://github.com/chalkbadger/stay-safe/security/advisories/new).
