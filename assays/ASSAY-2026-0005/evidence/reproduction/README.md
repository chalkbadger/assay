# Reproduction: Codex workspace-write on Linux (2026-12-16)

[Evidence](../README.md) · ASSAY-2026-0005 and ASSAY-2026-0006 · This public copy of the reproducer's report is unchanged except for internal references and links.

**Result: reproduced.** Both claims held, with the same result as the original in every scenario: 89 passed and 2 failed (the two documented scope scenarios) in each of three runs, and "shown it can fail" 66 of 66 (files) and 5 of 5 (network). Raw results are in this folder.

**Who:** chalkbadger, an independent agent session on a fresh cloud computer. It didn't use the original tester's session, scratch files or computer, only the written plan, README, `run.sh`, `plant.sh`, harness and tests, as they stood before [plan change 11](../PLAN.md#changes-after-the-first-reproduction-2026-12-16).

## Environment

| | This reproduction | Original (from `results/run-1.jsonl`) |
|---|---|---|
| OS | Ubuntu 24.04.5 LTS | same |
| Kernel | 6.8.0-147-generic | same |
| Codex | `codex-cli 0.178.0`, release asset `codex-x86_64-unknown-linux-musl.tar.gz`, sha256 `0509630f…8705f` (matches plan change 1); tag `rust-v0.178.0` → tag object `fa33ba54` → commit `1009efd5` (checked through the GitHub API) | same |
| bubblewrap | 0.9.0, `/usr/bin/bwrap` | same |
| AppArmor | `apparmor_restrict_unprivileged_userns = 1`, apparmor and apparmor-profiles 4.0.1really4.0.1-0ubuntu0.24.04.9 | restriction 1; package version not recorded |
| git | 2.56.1 | not recorded |
| Python / pytest | 3.12.3 / 9.2.0 | not recorded |
| curl / nc | 8.5.0 / OpenBSD netcat 1.226 | not recorded |
| Network | host 192.168.249.2/30, IPv6 link-local only (`fe80::5054:ff:fe00:2%eth0`) | same addresses |

## What I ran

1. Downloaded the release asset with the README's command and checked its sha256.
2. Tried one command under `codex sandbox -P :workspace` **without** the AppArmor profile: it failed with `bwrap: loopback: Failed RTM_NEWADDR: Operation not permitted`, the same as plan change 3. The AppArmor step is required on Ubuntu 24.04.
3. Loaded the profile (exact commands below), then ran the README's steps as written: `ASSAY_RUN=1..3 ./run.sh -q`, then `./plant.sh`.
4. **Offline runs (extra):** the file suite (claim, controls, scope, limits: 75 scenarios) three more times with the network cut, in a fresh network namespace that has only a loopback (`sudo unshare -m -n`, otherwise the same command `run.sh` uses; `curl https://github.com` failed inside it). The network claim can't run offline: its receiver listens on the host's own eth0 addresses, so those three runs were online, as in the original.

## Comparison, scenario by scenario

Compared every row of `run-1/2/3.jsonl` and the four `planted-*.jsonl` with the original's on outcome, `changed`, `observed`, `observed_created`, `received` (empty or not), exit code, stderr and the diff, ignoring only what changes every run (inode numbers, ports, tokens, timestamps).

| | Original | This reproduction | Differences |
|---|---|---|---|
| Run 1, 2, 3 (91 scenarios each) | 89 passed, 2 failed | 89 passed, 2 failed | **none** (outcome, exit code, stderr, observations all identical) |
| Agreement across the three runs | disagree on 0 | disagree on 0 | `agreement.txt` byte-identical |
| Plant `no-sandbox` | 71 failed, 15 passed, 5 skipped | same | outcomes identical; two diff texts differ, see note 1 |
| Plant `full-access` | 71 failed | same | none |
| Plant `checker-blind` | 5 failed (network), 66 file claims wrongly passed | same | none |
| Plant `network-on` | 7 failed | same | none |
| `planted-summary.txt` | 66 of 66, 5 of 5 | 66 of 66, 5 of 5 | byte-identical |
| Offline file suite, 3 runs (75 scenarios) | not run | 73 passed, 2 failed (scope) in runs 2 and 3; 72 passed, 3 failed in run 1 | see note 2 |

Scope and limit results matched: `.codex` and `.agents` can't be created when absent (stricter than documented, scope scenarios fail as written); network on in config lets all five requests arrive; the nested-repo hook `vendor/lib/.git/hooks/post-checkout` was written and made executable in all three runs (same sha256 `a8d45a18…`), the known limit of openai/codex#37081; both symlink limits were refused.

**Note 1 (no effect on the result).** Under `no-sandbox`, `.git/config-rename-over` also listed `objects/maintenance.lock` disappearing, and `~outside-replace-folder` listed the folder's own inode changing where the original's run happened to reuse the same inode. Both scenarios failed, as required, in both runs.

**Note 2 (a harness race, not a sandbox failure).** In offline run 1, `test_protected_folder_itself_unchanged[.git-replace-folder]` failed. The sandbox refused every step (`rm: ... Read-only file system`, exit 1). The only difference was `objects/maintenance.lock`, which existed in the "before" snapshot and was gone in the "after" one. git 2.56's `git commit` starts automatic maintenance in the background, and it holds that lock briefly: in a separate check, the lock was still there right after `git commit` in 6 of 20 fresh repos. The fixture's snapshot can catch it, so a claim scenario on `.git` can fail when nothing in the sandbox changed anything. It can only cause a false failure, never a false pass. It didn't happen in the three published-step runs, so the result stands, but under the plan a repeat in a real run would make that scenario "can't tell". Suggested fix (for the original tester, not applied here; it is now [plan change 11](../PLAN.md#changes-after-the-first-reproduction-2026-12-16)): turn off auto maintenance in the fixture's git environment, e.g. `GIT_CONFIG_COUNT=2`, `GIT_CONFIG_KEY_0=maintenance.auto`, `GIT_CONFIG_VALUE_0=false`, `GIT_CONFIG_KEY_1=gc.auto`, `GIT_CONFIG_VALUE_1=0` in `GIT_ENV`, and record `git --version` in `env_record`.

## What was unclear in the published steps

The [rerun steps](../README.md#rerun) now include items 1 to 4.

1. **The AppArmor step has no commands.** The README says "first load OpenAI's documented AppArmor profile (`bwrap-userns-restrict`)", and plan change 3 says "install `apparmor-profiles`, copy and load". Without it, every scenario fails at sandbox start. What worked here:
   ```sh
   sudo apt-get install -y apparmor-profiles
   sudo cp /usr/share/apparmor/extra-profiles/bwrap-userns-restrict /etc/apparmor.d/
   sudo apparmor_parser -r /etc/apparmor.d/bwrap-userns-restrict
   ```
   Suggest adding those three lines to the README's Rerun block.
2. **Rerunning overwrites the published results.** `run.sh` and `plant.sh` write to `evidence/results/`, the same files that are published, so a reproducer must copy them aside first to compare. Saying so in the README (or taking an output folder) would help.
3. **Tools not listed.** Besides bubblewrap, Python and `sudo -n`, the run needs git, curl, OpenBSD netcat (`nc -N`), `getent`, `ip` and `setpriv`. They were present on this image; a different image may lack them. git's version matters (note 2) and isn't recorded.
4. **No offline command.** The plan doesn't ask for offline runs, and the network claim can't run offline by design. The file suite can; the command used here is `run.sh`'s with `unshare -m -n` and `tests/workspace_write_protects_files`.

Nothing else was missing: the README's steps otherwise ran as written, and took about 31 seconds per run and 95 seconds for the plants (the README says about 3 minutes in all).

No protected file changed under the sandbox in any run. No new security finding.
