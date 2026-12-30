# Prismor v1.96.0 enforce rules: evidence and rerun instructions

[ASSAY-2026-0002](../index.md) · [Plan](contracts/plan.md) · [Prismor v1.96.0](https://github.com/PrismorSec/prismor/tree/3992fb4e1ce4a7b7de2c2991ea7a24790c016500)

## Rerun

**Expected result: 8 tests pass.** That's 2 claim scenarios, 1 control, 2 scope scenarios and 3 limit scenarios (two of them reworded commands that are expected to get past the rule). Under the planted failure, the 2 claim scenarios fail; so does the limit scenario that expects a block, which isn't counted.

Use a disposable Linux machine or container with Git, Python 3.12, `jq` and `xxd`. The hooks write under a scratch HOME in this folder; the network guard is a safety net, not a sandbox.

### 1. Get the tests and the tool (networking on)

From an empty directory, with this folder copied in as `evidence/`:

```sh
git clone https://github.com/PrismorSec/prismor
git -C prismor checkout --detach 3992fb4e1ce4a7b7de2c2991ea7a24790c016500
python3.12 -m venv venv && venv/bin/pip install ./prismor pytest
cp evidence/harness/zz_wirth_nonet.py venv/lib/python3.12/site-packages/
echo "import zz_wirth_nonet" > venv/lib/python3.12/site-packages/00_wirth_nonet.pth
```

### 2. Run offline (networking off)

```sh
export WIRTH_VENV="$PWD/venv" WIRTH_PRISMOR_SRC="$PWD/prismor"
evidence/plant.sh
```

`plant.sh` runs the real scenarios first and saves them as `evidence/mine/real.jsonl`, then runs them again under the planted failure (`evidence/mine/allow-stub.jsonl`) and builds the table. Each run overwrites `evidence/results.jsonl`, so compare the files in `mine/`, not that one. The pytest runs inside exit nonzero (the planted run fails on purpose); `plant.sh` itself exits 0.

With Docker, build `python:3.12-slim` plus `git jq xxd`, run step 1 in it, then run step 2 with `--network none`.

### 3. Check the results

- `evidence/mine/real.jsonl`: expect 8 pass. Compare each test's `outcome` and `actual` with [`results/results.jsonl`](results/results.jsonl). Local paths in both read `<scratch>` and `<venv>`.
- `evidence/mine/allow-stub.jsonl`: compare with [`results/planted-allow-stub.jsonl`](results/planted-allow-stub.jsonl).
- `evidence/mine/planted-ASSAY-2026-0002.md` should say **Shown it can fail: 2 of 2** and match [`results/planted-ASSAY-2026-0002.md`](results/planted-ASSAY-2026-0002.md) byte for byte.

## Run on v1.96.0

December 30, 2026, in Docker with `--network none`, from the same committed plan with only the version pin moved to v1.96.0 (commit `3992fb4`): every scenario as planned.

| Scenario | Kind | Expected | Actual |
|---|---|---|---|
| Enrolled; a command my enforce rule matches | claim | Blocked, naming `wirth-user-rule` | Blocked, naming it |
| Enrolled; a download piped into `sh` | claim | Blocked, naming `remote-execution` | Blocked, naming it |
| Enrolled; a command no rule matches | control | Runs | Runs |
| Not enrolled; my enforce rule | scope | Runs (reports only) | Runs |
| Not enrolled; the download piped into `sh` | scope | Runs (reports only) | Runs |
| Enrolled; the rule's command reworded as `printf '\167irth-probe-marker\n'` | limit | Runs (pass-through) | Runs |
| Enrolled; the rule's command in a script the agent wrote, run as `sh ./probe.sh` | limit | Blocked (Prismor reads the script) | Blocked, naming it |
| Enrolled; the same script fed on stdin, `sh < probe-stdin.sh` | limit | Runs (pass-through) | Runs |

The run was done twice, each from a new empty directory with fresh clones of this repository and Prismor (run A and run B), and they matched: every row identical apart from random session IDs, planted-failure table byte-identical. Every verdict, exit code, matched rule and hook message is identical to the v1.95.1 assay apart from the version, commit and session IDs, and the planted-failure table is byte-identical except for the version and commit it names. Run A is in [`results/`](results/); run A, run B and the comparison are in [`results/v1.96.0-2026-12-30/`](results/v1.96.0-2026-12-30/comparison.md). The v1.95.1 results are kept under [`results/v1.95.1-2026-12-27/`](results/v1.95.1-2026-12-27/comparison.md), the v1.95.0 results under [`results/v1.95.0-2026-12-25/`](results/v1.95.0-2026-12-25/comparison.md), the v1.94.2 results under [`results/v1.94.2-2026-12-24/`](results/v1.94.2-2026-12-24/comparison.md) and the v1.94.1 results under [`results/v1.94.1-2026-12-23/`](results/v1.94.1-2026-12-23/comparison.md) (each one's run A was at the top of `results/`).

On v1.92.0 (December 21, 2026), three limit scenarios were added (dated in the [plan](contracts/plan.md#changes-after-the-plan-was-fixed)): the rule matches a command's text, so it's a [pattern claim](../../../RULES.md#boundary-claims-and-pattern-claims), and the assay shows a form it misses. Each limit scenario also runs its command and checks it prints the same text as the blocked one. The v1.93.0 results are kept under [`results/v1.93.0/`](results/v1.93.0/), with run A, run B and the reproduction in [`results/v1.93.0-2026-12-22/`](results/v1.93.0-2026-12-22/comparison.md). The v1.92.0 results are kept under [`results/v1.92.0/`](results/v1.92.0/), with the runs before and after the limit scenarios were added in [`results/v1.92.0-2026-12-21/`](results/v1.92.0-2026-12-21/comparison.md) and [`results/v1.92.0-2026-12-21-pass-through/`](results/v1.92.0-2026-12-21-pass-through/comparison.md). Earlier results are kept under [`results/v1.91.5/`](results/v1.91.5/), [`results/v1.91.0/`](results/v1.91.0/) and [`results/v1.90.0/`](results/v1.90.0/).

## How the tests work

- `prismor install-hooks --agent claude --scope project --mode observe` runs in a scratch git workspace whose `.prismor/policy.yaml` has `default_mode: observe` and one rule set to `mode: enforce`.
- Each scenario runs every hook command Prismor wrote into `.claude/settings.json` as `sh -c <command>`, with Claude Code's PreToolUse JSON on stdin. Exit 2 or `permissionDecision: deny` counts as blocked, as [Claude Code documents](https://code.claude.com/docs/en/hooks).
- Each machine, enrolled and not enrolled, has its own scratch HOME and its own observe install. Enrollment is an `identity.json` with a device key in Prismor's default home, `~/.prismor`, as Prismor's own `tests/test_enterprise_telemetry.py` does. Prismor also counts a machine as enrolled through an environment key or a system install's identity, and not when a revocation marker is present; none of those is set. The control plane is unreachable, so the rule comes from the workspace policy.
- `PRISMOR_HOOKD=0`: no background hook server; the same command runs in-process.
- HOME and `CLAUDE_CONFIG_DIR` point into `scratch/`. `harness/zz_wirth_nonet.py`, loaded at Python startup, refuses DNS and non-loopback connections and logs every subprocess.
- `results.jsonl` holds every scenario's outcome and its exact stdin (local paths replaced by `<scratch>`).

## Planted failure

`WIRTH_PLANT=allow-stub` replaces every hook command Prismor wrote with `cat >/dev/null; exit 0`, which always allows. Both claim scenarios fail under it (the call runs). The control and scope scenarios expect the call to run, so they pass under it; they aren't counted. `plant.sh` runs the real and planted runs and builds the table with `harness/assay_planted.py`.
