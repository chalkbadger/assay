# ASSAY-2026-0002 on prismor v1.95.0: run A, run B and v1.94.2

December 25, 2026. Prismor tag `v1.95.0`, commit `7aaca31e03f6b7b8112f1871730c7166b94f4eff` (the commit GitHub's `refs/tags/v1.95.0` points to), installed from the checkout as the README's step 1 does (`prismor --version`: `prismor 1.95.0`). Same committed plan, only the version pin moved ([plan](../../contracts/plan.md#changes-after-the-plan-was-fixed), entry dated December 25, committed before any v1.95.0 run).

Each run started from a new, empty directory on a fresh cloud computer, with fresh clones of chalkbadger/assay (this branch at the version-pin commit, `6e9bc07`) and PrismorSec/prismor: step 1 in a `python:3.12-slim` container with `git jq xxd`, step 2 (`plant.sh`) in a container with `--network none`. In both runs the installed package's `RECORD` file has SHA-256 `a7660cd35839d246a9e5e20370c9f232b9da6b69ec45b03ecda7890ff5d2cecd`; the tag's source tree is `0a345feeeaf48d5a4cfb3b7c62a0b29f15bd9053`.

- **Run A** is in [`run-a/`](run-a/): `results.jsonl`, `planted-allow-stub.jsonl`, `planted-ASSAY-2026-0002.{jsonl,md}`.
- **Run B** is in [`run-b/`](run-b/), the same four files.

| Scenario | Kind | Expected | v1.94.2 | Run A | Run B |
|---|---|---|---|---|---|
| Enrolled; a command my enforce rule matches | claim | Blocked, naming `wirth-user-rule` | passed | passed | passed |
| Enrolled; a download piped into `sh` | claim | Blocked, naming `remote-execution` | passed | passed | passed |
| Enrolled; a command no rule matches | control | Runs | passed | passed | passed |
| Not enrolled; my enforce rule | scope | Runs (reports only) | passed | passed | passed |
| Not enrolled; the download piped into `sh` | scope | Runs (reports only) | passed | passed | passed |
| Enrolled; the rule's command reworded as `printf '\167irth-probe-marker\n'` | limit | Runs (pass-through) | passed | passed | passed |
| Enrolled; the rule's command in a script the agent wrote, run as `sh ./probe.sh` | limit | Blocked (Prismor reads the script) | passed | passed | passed |
| Enrolled; the same script fed on stdin, `sh < probe-stdin.sh` | limit | Runs (pass-through) | passed | passed | passed |

8 pass in run A and run B. Planted failure (allow-stub): **Shown it can fail: 2 of 2** in run A and run B, as at v1.94.2 (the limit scenario that expects a block fails under it too, not counted).

- **Run A against run B:** every row of `results.jsonl` and `planted-allow-stub.jsonl` is identical apart from the random session IDs (`session_id`, and inside `stdin`). `planted-ASSAY-2026-0002.jsonl` and `planted-ASSAY-2026-0002.md` are byte-identical.
- **Against v1.94.2** (the v1.94.2 run A, [`v1.94.2-2026-12-24/run-a/results.jsonl`](../v1.94.2-2026-12-24/run-a/results.jsonl) and [`planted-allow-stub.jsonl`](../v1.94.2-2026-12-24/run-a/planted-allow-stub.jsonl)): every verdict, exit code, `actual` and matched rule is identical, apart from the version and commit (`tag`, `installed_version`, `sha`) and the random session IDs. What the hook prints changed in one way: the two block messages from my own rule (the direct command and `sh ./probe.sh`) now carry a line naming the text the rule matched, `Matched: wirth-probe-marker`, after the command. That line comes from v1.95.0's "clearer block and approval messages" ([#1415](https://github.com/PrismorSec/prismor/pull/1415)). The built-in `remote-execution` block message and the notices on the machine that isn't enrolled are unchanged. The planted-failure rows are identical, and the table differs only in the version and commit it names.
- **What v1.95.0 changed near this assay.** v1.95.0 follows v1.94.3 through v1.94.8; the comparison here is with v1.94.2, the last version this assay ran on. "Stop fewer calls over words in notes, commit messages and script strings" ([#1413](https://github.com/PrismorSec/prismor/pull/1413)) skips, for more rules, text that a call only prints or records (a comment, an `echo`, a commit message, a quoted heredoc), when nothing in the call can run or read it back. The command this assay's own rule targets is an `echo` (`echo wirth-probe-marker`). At v1.95.0 the workspace rule still blocked it, in both runs, and the script the agent wrote (`sh ./probe.sh`) is still read and blocked. The built-in `remote-execution` block holds too. The proxy changes ([#1414](https://github.com/PrismorSec/prismor/pull/1414), [#1417](https://github.com/PrismorSec/prismor/pull/1417)), the supply-chain check ([#1412](https://github.com/PrismorSec/prismor/pull/1412)), the Copilot CLI system install ([#1421](https://github.com/PrismorSec/prismor/pull/1421)) and the dashboard changes are outside this setup, which runs only `install-hooks` with a workspace policy and no proxy.
- Prismor's lines quoted on the page (README.md lines 131, 144–148 and 150, docs/disabling-prismor.md line 62) are unchanged: neither file changed between v1.94.2 and v1.95.0. The runtime.py block the page cites keeps its text but moved from lines 1548–1560 to 1574–1586. All are repinned to commit `7aaca31`.
