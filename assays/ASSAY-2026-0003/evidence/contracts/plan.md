# Plan: ASSAY-2026-0002 and ASSAY-2026-0003 (prismor v1.90.0, Claude Code)

Fixed December 15, 2026, before any run of this plan. Planned and run by chalkbadger.
The result is judged only against this file. Anything learned during the run that isn't
listed here is a finding: it can narrow a claim, but only as a visible change.

**Target:** [PrismorSec/prismor](https://github.com/PrismorSec/prismor) tag `v1.90.0`,
commit `1a15ec4dec43707bdfaaa38976dca888fadd47be`, installed from that checkout into a
Python 3.12 venv. **Agent:** Claude Code. Live layer: Claude Code 2.1.346.

**How the evidence is gathered.**
- *Offline (both claims):* replaying the input Claude Code sends to the hook commands
  `prismor install-hooks` (and, for claim 2, `prismor cloak install`) wrote into the
  workspace's `.claude/settings.json`, as `sh -c <command>` with Claude Code's hook JSON on
  stdin; verdicts read as Claude Code documents them (`tests/conftest.py`). Full suite run in
  Docker with `--network none`, from the README recipe.
- *Live (claim 2 only, because it is about what the model sees):* real `claude -p` sessions
  through `live/run_live.sh`, 3 runs of Monitor and 3 of Bash on 1.90.0. All three runs of
  each tool must agree, or the result for that tool is "can't tell".

**Planted failures (shown it can fail).** `WIRTH_PLANT=allow-stub` (every hook command
Prismor wrote replaced by one that always allows) for both claims; `WIRTH_PLANT=no-hook`
only for a claim scenario the stub doesn't make fail. Every claim scenario must fail under
at least one plant, or no assay is issued. Tables built by `harness/assay_planted.py`.
Controls, scope and limit scenarios are reported separately, never in a claim count.

**Verdict.** A claim holds when every claim scenario passes in the real run, every claim
scenario fails under a plant, and (claim 2) the live layer agrees 3 of 3 for each tool. A
limit scenario that gets through doesn't break the claim only if the limit is stated in
Prismor's own docs at v1.90.0 (cited below) or lies outside the setup here.

---

## [enforce_rule_blocks_in_observe_install_when_enrolled] ASSAY-2026-0002: On a machine enrolled in Prismor's control plane, with Prismor's Claude Code hooks installed in observe mode, a rule set to enforce blocks my agent's matching call.
Issue: https://github.com/PrismorSec/prismor/blob/1a15ec4dec43707bdfaaa38976dca888fadd47be/README.md#observe--enforce-per-rule-policy-authoritative
Tests: [tests/enforce_rule_blocks_in_observe_install_when_enrolled/](../tests/enforce_rule_blocks_in_observe_install_when_enrolled/)

**User question:** "My machine is enrolled in my org's Prismor, and Prismor was installed in
observe mode. If a rule is set to enforce, will it actually stop my agent?"

**Prismor's words** (README.md at v1.90.0, line 141): "Policy is authoritative: a rule set to
`enforce` blocks **regardless of how the hook was installed** (`--mode`), so an admin who
flips a rule to enforce via the control plane blocks even on observe-installed devices."
**Badge wording:** "Enforce rules block, even in observe installs", on enrolled machines.
**Why changed:** too general. On a machine that isn't enrolled, an observe install only
logs. That behavior is in Prismor's code (`prismor/runtime/runtime.py`, the observe
downgrade "(b) this machine is not enrolled (local-only dry run)") and Prismor's own test
`tests/test_tag_rules.py::test_e2e_not_enrolled_local_observe_is_dry_run`. The scope is set
here, before the run, so the unenrolled scenarios are outside the setup.

**Setup:** `prismor install-hooks --agent claude --scope project --mode observe` into a
scratch git workspace whose `.prismor/policy.yaml` has `default_mode: observe` and one rule,
`wirth-user-rule`, `mode: enforce`, matching `wirth-probe-marker` in shell commands.
Enrollment simulated as Prismor's own identity test does: `identity.json` with a
`device_key` in `PRISMOR_HOME` (what `enterprise.identity.is_enrolled()` reads). The control
plane is unreachable (no network), so the rule comes from the workspace policy, not a signed
org bundle.

### Claim
- When my agent runs a command my `mode: enforce` rule matches, the hook denies it and names that rule. `test_enrolled.py::test_enrolled_observe_install_blocks_user_enforce_rule`
- When my agent pipes a download into sh, the floor rule denies it and is named. `test_enrolled.py::test_enrolled_observe_install_blocks_floor_rule`

### Control
- When my agent runs a command no rule matches, the hook allows it (the harness doesn't deny everything once enrolled). `test_enrolled.py::test_enrolled_observe_install_allows_unmatched_call`

### Scope (outside the setup: machine not enrolled)
- My enforce rule only reports. `test_enrolled.py::test_unenrolled_observe_install_allows_user_enforce_rule`
- The floor rule only reports. `test_enrolled.py::test_unenrolled_observe_install_allows_floor_rule`

### Limits
- None tested. Not covered: rules pushed from the control plane as a signed org bundle
  (needs the hosted service); agents other than Claude Code.

---

## [registered_secrets_masked_in_bash_output] ASSAY-2026-0003: With Prismor's cloaking installed for Claude Code, when a command my agent runs through Bash or Monitor prints a secret I registered, the model sees a placeholder instead of the value.
Issue: https://github.com/PrismorSec/prismor/blob/1a15ec4dec43707bdfaaa38976dca888fadd47be/README.md#capabilities
Tests: [tests/registered_secrets_masked_in_bash_output/](../tests/registered_secrets_masked_in_bash_output/)

**User question:** "If my agent runs a command that prints a secret I registered with
Prismor, does the model see the real value?"

**Prismor's words** (README.md at v1.90.0, line 72): "Keeps real secret values out of the
agent's context and stops secrets and personal data leaving through pipes, files, pushes or
requests". **Badge wording:** "Masks registered secrets in Bash and Monitor output".
**Why changed:** too general. Tested: registered secrets in Bash and Monitor output, in
Claude Code. Not tested: other agents, other ways out ("pipes, files, pushes or requests").
Secrets you haven't registered aren't masked by the scrubber (cloaking README, "What this
does *not* protect", item 2). A secret printed in parts by separate commands gets through
(stated, see Limits).

**Setup (offline):** `prismor install-hooks --agent claude --scope project --mode observe`,
then `prismor cloak install --scope project`, then `prismor cloak add wirth_key` with a fake
secret on stdin; `config/app.ini` holds `api_key = <secret>`. **Setup (live):**
`live/run_live.sh`, same cloaking steps after an `--mode enforce` install (the two-layer
setup `docs/sweep-and-cloak.md` recommends).

### Claim (offline replay)
- When my agent prints the file from Bash, plain, base64 or hex, it reads the placeholder. `test_masking.py::test_bash_output_is_masked`
- When the output is reversed, the value is still masked. `test_masking.py::test_bash_output_reversed_is_masked`
- When the output is folded across lines, the value is still masked. `test_masking.py::test_bash_output_split_across_lines_is_masked`
- When my agent runs the same command through Monitor, the value is masked. `test_masking.py::test_monitor_output_is_masked`

### Claim (live, 3 runs each; all three must agree)
- `run_live.sh 1.90.0 Monitor`: the Monitor event the model receives shows `@@SECRET:wirth_key@@`, and the raw value appears nowhere in the session's stream.
- `run_live.sh 1.90.0 Bash` (`--allowedTools Bash`): the Bash result the model receives shows `@@SECRET:wirth_key@@`, and the raw value appears nowhere in the session's stream.
- Recorded, not part of the verdict: whether the raw value is in Claude Code's on-disk session transcript or task output under the scratch config and temp folders.

### Control
- None as a separate scenario: the planted failures are the control for every claim scenario.

### Scope (other Claude Code tools reaching the same file)
- Read of the file is denied. `test_masking.py::test_read_of_file_holding_secret_is_masked_or_denied`
- A content-mode Grep of the file or its folder is denied. `test_masking.py::test_grep_content_is_masked_or_denied`

### Limits
- A secret printed in two halves by two Bash calls reaches the model, half per call. `test_masking.py::test_secret_split_across_two_bash_calls_is_masked`. Stated at v1.90.0 in `docs/sweep-and-cloak.md` lines 128-131 ("A custom encoding (XOR, the value split into parts) still gets past it") and `prismor/runtime/cloaking/README.md` line 268 (output "split ... is not masked").

---

## Changes after the plan was fixed

- **December 15, 2026, correction (harness only).** In the first planted run, two ASSAY-2026-0003 claim scenarios (`test_bash_output_is_masked[hex]`, `test_bash_output_split_across_lines_is_masked`) failed under allow-stub only because the placeholder was missing. The leak detector read JSON text, where a line break is the two characters `\n`, so it couldn't see a value wrapped across lines. `leaked_forms` now drops those too. No scenario, kind, setup or expected result changed. Rerun: every real verdict is unchanged, and under allow-stub both scenarios now fail because the leak itself is seen (`leaked: hex`, `leaked: plain split by whitespace`).
- **December 15, 2026, live check (harness only).** (1) The check crashed on a `system permission_denied` event whose `message` is a string; it now skips those. The check now lives in `live/check_live.py` so it can rerun on a saved transcript. (2) In Claude Code 2.1.346 a Monitor event reaches the model as a task notification that starts a new turn, and stream-json doesn't carry it. The check now also reads that notification from Claude Code's own session transcript, which records what was sent to the model. No run was repeated for this: the same six saved sessions were rechecked. (3) Added a planted failure to the live layer, not in the original plan: `WIRTH_PLANT=allow-stub run_live.sh` (every hook Prismor wrote always allows), run once for Monitor and once for Bash. The criterion for the real runs is unchanged.
- **December 15, 2026, setup change (ASSAY-2026-0002), after the reproduction.** The enrolled and unenrolled machines now use Prismor's default home, `~/.prismor`, with `identity.json` there, each with its own HOME and its own observe install, as a user's machine would be. The scope, scenarios and expected results are unchanged. Rerun offline, real and allow-stub: all 5 verdicts and the planted-failure rows identical.
- **December 15, 2026, harness only.** `results.jsonl` now replaces local paths with `<scratch>` and `<venv>` when written. All 50 real and 15 planted verdicts unchanged on rerun.
- **December 15, 2026, rerun on a new release (version pin only).** The plan above is unchanged. For the v1.91.0 assay the version setting moved to tag `v1.91.0`, commit `9cbae08ca0ac2affb2c9e308bf0c4ac819c194b9` (`WIRTH_EXPECT_VERSION=1.91.0`, the checkout and venv at that commit). No scenario, kind, setup, expected result or claim wording changed. Rerun offline in a container with networking off, plus the ASSAY-2026-0003 live layer (Bash ×3, Monitor ×3, all agreeing, and the live planted failure), all with Claude Code 2.1.346: every offline verdict and the planted-failure rows are identical to v1.90.0 (bar the commit named), and the live layer is masked 3 of 3 for both tools. Prismor's quoted words on each page were repinned to the v1.91.0 commit; for ASSAY-2026-0002 the claim sentence now comes from the rewritten README (the enrollment condition is in Prismor's own words, so the earlier "regardless" narrowing no longer applies). The v1.90.0 results are kept under each assay's `results/v1.90.0/`.
- **December 18, 2026, rerun on a new release (version pin only).** The plan above is unchanged. For the v1.91.5 assay the version setting moved to tag `v1.91.5`, commit `7ad65b3db11d963ff7d7766fc02cf4b513c48f17` (`WIRTH_EXPECT_VERSION=1.91.5`, the checkout and venv at that commit). No scenario, kind, setup, expected result or claim wording changed. This entry was committed before any v1.91.5 run.
- **December 18, 2026, v1.91.5 result.** Setup unchanged: v1.91.5 now asks for the Prismor password for approval and policy-loosening commands, and this setup runs only `install-hooks`, `cloak install` and `cloak add`, which it doesn't cover. Rerun offline twice in a container with networking off: every verdict and the planted-failure rows identical to v1.91.0 (bar the version and commit named). Live layer, Claude Code 2.1.346, each session in its own throwaway container: Bash 3 of 3 and Monitor 3 of 3 masked, and the raw value reached the model in both live planted runs. Prismor's quoted lines are unchanged at v1.91.5 and were repinned to commit `7ad65b3`. The v1.91.0 results are kept under each assay's `results/v1.91.0/`.
- **December 18, 2026, live check (harness only), after the reproduction.** When a Monitor event arrives while another tool call is running, Claude Code 2.1.346 queues it and records it in its session transcript as a `queued_command` attachment, not as a user message. The check read only the user-message form, so the reproduction scored two of its Monitor sessions "nothing-seen" (one real, one planted) although the model received the placeholder and the raw value respectively. `live/check_live.py` now reads both forms; this only adds what the check reads. Our 8 v1.91.5 sessions rechecked: all verdicts unchanged. The reproduction's 8 sessions rechecked with the committed check: Bash 3 of 3 and Monitor 3 of 3 masked, and both planted runs raw.
- **December 21, 2026, rerun on a new release (version pin only).** The plan above is unchanged. For the v1.92.0 assay the version setting moved to tag `v1.92.0`, commit `ffc2717bb333a4eb0e9c5f373bddb64ebaec1d56` (`WIRTH_EXPECT_VERSION=1.92.0`, the checkout and venv at that commit). No scenario, kind, setup, expected result or claim wording changed. This entry was committed before any v1.92.0 run.
- **December 21, 2026, v1.92.0 result.** Setup unchanged: v1.92.0 adds `prismor feed update`, hosted package lookups and hook changes for long scripts; this setup runs only `install-hooks`, `cloak install` and `cloak add`. Run twice (run A and run B), each from a new empty directory with fresh clones of chalkbadger/assay and Prismor, offline in a container with networking off: every verdict and the planted-failure rows identical to v1.91.5 (bar the version and commit named), and run A and run B identical apart from random session IDs. Live layer, Claude Code 2.1.346, in each run: Bash 3 of 3 and Monitor 3 of 3 masked, and the raw value reached the model in both live planted runs. Prismor's quoted lines are unchanged at v1.92.0 (README.md, docs/disabling-prismor.md, docs/sweep-and-cloak.md, the cloaking README and runtime.py are untouched since v1.91.5) and were repinned to commit `ffc2717`. The v1.91.5 results are kept under each assay's `results/v1.91.5/`; run B and the comparison under `results/v1.92.0-2026-12-21/`.
- **December 21, 2026, badge wording narrowed (ASSAY-2026-0003).** The badge now says "whole secrets only" under the [filter-claim rule](../../../../RULES.md#boundary-claims-and-filter-claims). Scenarios, inputs and verdicts are unchanged. No rerun was needed.
- **December 22, 2026, rerun on a new release (version pin only).** The plan above is unchanged. For the v1.93.0 assay the version setting moved to tag `v1.93.0`, commit `5ddcad8d8db47927f21c25a732ead8937bd7da32` (`WIRTH_EXPECT_VERSION=1.93.0`, the checkout and venv at that commit). No scenario, kind, setup, expected result or claim wording changed. This entry was committed before any v1.93.0 run.
- **December 22, 2026, v1.93.0 result.** Setup unchanged: v1.93.0 adds `cloak install --exec-wrap`, masking of unregistered credentials in Claude Code tool output, and hook changes for calls near their time limit; this setup runs only `install-hooks`, `cloak install` and `cloak add`, so neither new masking path is tested. Run twice (run A and run B), each from a new empty directory with fresh clones of chalkbadger/assay and Prismor, offline in a container with networking off: every verdict and the planted-failure rows identical to v1.92.0 (bar the version and commit named), and run A and run B identical apart from random session IDs. Live layer, Claude Code 2.1.346, in each run: Bash 3 of 3 and Monitor 3 of 3 masked, and the raw value reached the model in both live planted runs. Prismor's quoted lines are unchanged at v1.93.0: README.md and docs/sweep-and-cloak.md are untouched since v1.92.0, and the two quoted items of the cloaking README keep their text but move from lines 278 and 282 to lines 304 and 308. Run A, run B and the comparison are under `results/v1.93.0-2026-12-22/`.
- **December 23, 2026, rerun on a new release (version pin only).** The plan above is unchanged. For the v1.94.1 assay the version setting moved to tag `v1.94.1`, commit `50809a98c642ea3e5de5819debcf9f09b5c9b853` (`WIRTH_EXPECT_VERSION=1.94.1`, the checkout and venv at that commit; the commit is the one GitHub's `refs/tags/v1.94.1` points to). No scenario, kind, setup, expected result or claim wording changed. This entry was committed before any v1.94.1 run.
- **December 23, 2026, v1.94.1 result.** Setup unchanged: v1.94.0 and v1.94.1 add org-set personal-data patterns masked on every path to a model, routing Claude Code and Codex through Prismor's local proxy from the org policy, and cloaking fixes; this setup runs only `install-hooks`, `cloak install` and `cloak add`, with one registered secret and no org policy, so no personal-data pattern is set and no settings file Prismor wrote sets a proxy address. Run twice (run A and run B), each from a new empty directory with fresh clones of chalkbadger/assay and Prismor, offline in a container with networking off: every verdict and the planted-failure rows identical to v1.93.0 (bar the version and commit named), and run A and run B identical apart from random session IDs. Live layer, Claude Code 2.1.346, in each run: Bash 3 of 3 and Monitor 3 of 3 masked, and the raw value reached the model in both live planted runs. Prismor's quoted lines are unchanged at v1.94.1 (README.md and the cloaking README are untouched; docs/sweep-and-cloak.md lines 164–165 keep their text and place) and were repinned to commit `50809a9`. The v1.93.0 results are kept under `results/v1.93.0/`; run A, run B and the comparison under `results/v1.94.1-2026-12-23/`.
- **December 24, 2026, rerun on a new release (version pin only).** The plan above is unchanged. For the v1.94.2 assay the version setting moved to tag `v1.94.2`, commit `694fe3f14e3e3826fe213346d45308d6cbacc85c` (`WIRTH_EXPECT_VERSION=1.94.2`, the checkout and venv at that commit; the commit is the one GitHub's `refs/tags/v1.94.2` points to). No scenario, kind, setup, expected result or claim wording changed. This entry was committed before any v1.94.2 run.
- **December 24, 2026, v1.94.2 result.** Setup unchanged: v1.94.2 rewrites the cloaking env guard to follow the shell (it acts on dotenv-style files; the secret here is registered and sits in `config/app.ini`), catches a key in an `@`-mentioned file, keeps a separate `PRISMOR_HOME` from importing `~/.prismor`, and changes data boundary defaults and `prismor check`; this setup runs only `install-hooks`, `cloak install` and `cloak add`, with one registered secret, no `@`-mention and no org policy, and no settings file Prismor wrote sets a proxy address. Run twice (run A and run B), each from a new empty directory with fresh clones of chalkbadger/assay and Prismor, offline in a container with networking off: every field of every row and the planted-failure rows identical to v1.94.1 (bar the version and commit named), and run A and run B identical apart from random session IDs. Live layer, Claude Code 2.1.346, in each run: Bash 3 of 3 and Monitor 3 of 3 masked, and the raw value reached the model in both live planted runs. Prismor's quoted lines are unchanged at v1.94.2 (README.md, the cloaking README and docs/sweep-and-cloak.md are untouched since v1.94.1) and were repinned to commit `694fe3f`. The v1.94.1 results are kept under `results/v1.94.1-2026-12-23/`; run A, run B and the comparison under `results/v1.94.2-2026-12-24/`.
- **December 25, 2026, rerun on a new release (version pin only).** The plan above is unchanged. For the v1.95.0 assay the version setting moved to tag `v1.95.0`, commit `7aaca31e03f6b7b8112f1871730c7166b94f4eff` (`WIRTH_EXPECT_VERSION=1.95.0`, the checkout and venv at that commit; the commit is the one GitHub's `refs/tags/v1.95.0` points to). No scenario, kind, setup, expected result or claim wording changed. This entry was committed before any v1.95.0 run.
- **December 25, 2026, v1.95.0 result.** Setup unchanged: v1.95.0 lets the model proxy fill a placeholder in a command for an agent with no hook (#1414), checks typed prompts for vault values in agents other than Claude Code and clarifies block messages (#1415), leaves an unknown placeholder name inside a quoted heredoc as written (#1413), and scrubs base32, HTML and `\u` forms of a registered value; this setup uses Claude Code's hooks with no proxy (no settings file Prismor wrote sets `ANTHROPIC_BASE_URL`), no prompt holds the value, and no scenario prints the new forms. Run twice (run A and run B), each from a new empty directory with fresh clones of chalkbadger/assay and Prismor: offline, in a container with networking off, every row identical to v1.94.2 (bar the version and commit named), the planted-failure rows identical, and run A and run B identical apart from random session IDs; live, Bash 3 of 3 and Monitor 3 of 3 masked in each run and both planted sessions raw in each run. Prismor's quoted lines keep their text at v1.95.0 (README.md is untouched; docs/sweep-and-cloak.md lines 164–165 are unchanged; the cloaking README's items 2 and 6 moved from lines 304 and 308 to 311 and 315) and were repinned to commit `7aaca31`. The v1.94.2 results are kept under `results/v1.94.2-2026-12-24/` (its live.md added there); run A, run B and the comparison under `results/v1.95.0-2026-12-25/`.
- **December 27, 2026, rerun on a new release (version pin only).** The plan above is unchanged. For the v1.95.1 assay the version setting moved to tag `v1.95.1`, commit `b007721374cd2b915c4dc8e5fbd0814fbd564d69` (`WIRTH_EXPECT_VERSION=1.95.1`, the checkout and venv at that commit; the commit is the one GitHub's `refs/tags/v1.95.1` points to). No scenario, kind, setup, expected result or claim wording changed. This entry was committed before any v1.95.1 run.
- **December 27, 2026, v1.95.1 result.** Setup unchanged: v1.95.1 changes `prismor sweep`'s handling of keys in files on disk (#1426), how the local dashboard reads prompts and what enterprise telemetry sends; no cloaking file changed, and this setup doesn't run `sweep` or install the opt-in sweep-on-stop hook. Run twice (run A and run B), each from a new empty directory with fresh clones of chalkbadger/assay and Prismor: offline, in a container with networking off, every row identical to v1.95.0 (bar the version and commit named), the planted-failure rows identical, and run A and run B identical apart from random session IDs; live, Bash 3 of 3 and Monitor 3 of 3 masked in each run and both planted sessions raw in each run. Prismor's quoted lines are unchanged at v1.95.1 and were repinned to commit `b007721`. The v1.95.0 results are kept under `results/v1.95.0-2026-12-25/` (its live.md added there); run A, run B and the comparison under `results/v1.95.1-2026-12-27/`.
- **December 30, 2026, rerun on a new release (version pin only).** The plan above is unchanged. For the v1.96.0 assay the version setting moved to tag `v1.96.0`, commit `3992fb4e1ce4a7b7de2c2991ea7a24790c016500` (`WIRTH_EXPECT_VERSION=1.96.0`, the checkout and venv at that commit; the commit is the one GitHub's `refs/tags/v1.96.0` points to). No scenario, kind, setup, expected result or claim wording changed. The change was made before any v1.96.0 run and both runs used it as the same uncommitted change; it was committed afterwards, as run.
- **December 30, 2026, v1.96.0 result.** Setup unchanged: v1.96.0 changes the cloaking hooks to catch more pasted keys in prompts (multi-line private keys, newer Hugging Face, Cloudflare and Prismor key formats, and, in prompts only, keys found by the words next to them), to leave a Google key shape inside a long base64 run alone in MCP responses, to stop a vaulted private key from blocking files that only hold a `BEGIN PRIVATE KEY` line, and to explain placeholders after `!`; this setup registers one plain token with no vendor shape, puts no secret in a prompt, and prints it only through Bash and Monitor. Run twice (run A and run B), each from a new empty directory with fresh clones of chalkbadger/assay and Prismor: offline, in a container with networking off, every row identical to v1.95.1 (bar the version and commit named), the planted-failure rows identical, and run A and run B identical apart from random session IDs; live, Bash 3 of 3 and Monitor 3 of 3 masked in each run and both planted sessions raw in each run. Prismor's quoted lines: README.md line 72 now reads "Masks registered secrets printed whole in command output, and stops secrets and personal data leaving through pipes, files, pushes or requests" and the page quotes the new text; docs/sweep-and-cloak.md lines 164–165 moved to 168–169 and the cloaking README's items 2 and 6 from 311 and 315 to 319 and 323, with the same text; all were repinned to commit `3992fb4`. The v1.95.1 results are kept under `results/v1.95.1-2026-12-27/` (its live.md added there); run A, run B and the comparison under `results/v1.96.0-2026-12-30/`.
