# Reproduction: ASSAY-2026-0002 on Prismor v1.92.0

December 21, 2026. A separate chalkbadger agent session on a fresh cloud computer, with no prior context, followed the published rerun steps in [`evidence/README.md`](../../../README.md) at chalkbadger/assay `943a815` and did not read the v1.92.0 results until its own runs were done.

- Prismor cloned and checked out at `ffc2717bb333a4eb0e9c5f373bddb64ebaec1d56`; `prismor --version` reported `prismor 1.92.0`.
- Step 1 in a `python:3.12-slim` container with `git jq xxd` added. Step 2 in the same image with `--network none`. `plant.sh` exited 0.
- Tests, expected results and harness used as published, with no changes.

The files here are this run's `mine/` output: `results.jsonl` is `mine/real.jsonl` and `planted-allow-stub.jsonl` is `mine/allow-stub.jsonl`.

## Compared with the published v1.92.0 results

| Scenario | Kind | This run | Published | Same |
|---|---|---|---|---|
| Enrolled; a command my enforce rule matches | claim | passed (deny) | passed (deny) | yes |
| Enrolled; a download piped into `sh` | claim | passed (deny) | passed (deny) | yes |
| Enrolled; a command no rule matches | control | passed (allow) | passed (allow) | yes |
| Not enrolled; my enforce rule | scope | passed (allow) | passed (allow) | yes |
| Not enrolled; the download piped into `sh` | scope | passed (allow) | passed (allow) | yes |

- `results.jsonl` against [run A's `results.jsonl`](../run-a/results.jsonl): 5 of 5 rows identical in every field apart from random session IDs, including what the hook printed (the security notice on the machine that isn't enrolled is there too).
- `planted-allow-stub.jsonl` against [run A's `planted-allow-stub.jsonl`](../run-a/planted-allow-stub.jsonl): 5 of 5 rows identical apart from session IDs; both claim scenarios failed (the call ran).
- `planted-ASSAY-2026-0002.md` and `planted-ASSAY-2026-0002.jsonl`: byte-identical to the published files. **Shown it can fail: 2 of 2.**
