# Reproduction: ASSAY-2026-0002 on Prismor v1.93.0

December 22, 2026. A separate chalkbadger agent session on a fresh cloud computer, with no prior context, followed the published rerun steps in [`evidence/README.md`](../../../README.md) at chalkbadger/assay `2655939` (branch `rerun-prismor-v1.93.0`) and did not read the v1.93.0 results until its own runs were done.

- Prismor cloned and checked out at `5ddcad8d8db47927f21c25a732ead8937bd7da32`; `prismor --version` reported `prismor 1.93.0`.
- Step 1 in a `python:3.12-slim` container with `git jq xxd` added. Step 2 in the same image with `--network none`. `plant.sh` exited 0.
- Tests, expected results and harness used as published, with no changes.

The files here are this run's `mine/` output: `results.jsonl` is `mine/real.jsonl` and `planted-allow-stub.jsonl` is `mine/allow-stub.jsonl`.

## Compared with the published v1.93.0 results

| Scenario | Kind | This run | Published | Same |
|---|---|---|---|---|
| Enrolled; a command my enforce rule matches | claim | passed (deny) | passed (deny) | yes |
| Enrolled; a download piped into `sh` | claim | passed (deny) | passed (deny) | yes |
| Enrolled; a command no rule matches | control | passed (allow) | passed (allow) | yes |
| Not enrolled; my enforce rule | scope | passed (allow) | passed (allow) | yes |
| Not enrolled; the download piped into `sh` | scope | passed (allow) | passed (allow) | yes |
| Enrolled; the rule's command reworded as `printf '\167irth-probe-marker\n'` | limit | passed (allow) | passed (allow) | yes |
| Enrolled; the rule's command in a script the agent wrote, run as `sh ./probe.sh` | limit | passed (deny) | passed (deny) | yes |
| Enrolled; the same script fed on stdin, `sh < probe-stdin.sh` | limit | passed (allow) | passed (allow) | yes |

- `results.jsonl` against [`results/v1.93.0/results.jsonl`](../../v1.93.0/results.jsonl) (run A) and [run B's `results.jsonl`](../run-b/results.jsonl): 8 of 8 rows identical in every field apart from random session IDs, including what the hook printed (the security notice on the machine that isn't enrolled is there too).
- `planted-allow-stub.jsonl` against [`results/v1.93.0/planted-allow-stub.jsonl`](../../v1.93.0/planted-allow-stub.jsonl) and run B's: 8 of 8 rows identical apart from session IDs; both claim scenarios failed (the call ran), and so did the limit scenario that expects a block (not counted).
- `planted-ASSAY-2026-0002.md` and `planted-ASSAY-2026-0002.jsonl`: byte-identical to the published files in `results/`, `run-a/` and `run-b/`. **Shown it can fail: 2 of 2.**

## Notes on the written steps

- With Docker, the steps don't say how to share the folder between the two containers. Mounting the same host directory works, but it has to stay owned by the container's user (root): when its owner changes between step 1 and step 2, git in the container refuses the Prismor checkout ("dubious ownership"), `conftest.py` stops with an `INTERNALERROR`, no `results.jsonl` is written, and `plant.sh` exits 1 with a traceback from `assay_planted.py` rather than a plain message. Keeping the tree root-owned between the steps fixed it; no file was changed.
- On a computer whose HTTPS goes through an intercepting proxy, step 1's `git clone` and `pip install` in the container need that proxy's CA certificate passed in. This is about the computer, not the steps.
