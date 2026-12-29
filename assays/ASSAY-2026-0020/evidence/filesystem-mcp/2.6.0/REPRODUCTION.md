# Independent reproduction: Filesystem MCP server 2.6.0, read-only (#135)

**Who ran it.** A separate agent session (Claude Opus, after a GPT session declined) on its own new cloud computer, working only from this folder's RUN.md, plan.md, `../../DEFINITION.md` and the committed scripts, at PR head `1ef318ed`. It read the committed results only after its own run was done. It contacted nobody and published nothing.

**When.** 2026-12-28, about 18:00–19:27 UTC. One run (`harness.py 3`), about 87 minutes.

## Result

`sh check_repro.sh reruns/repro-20261228T175939Z/results-run3.jsonl` exited 0 ("reproduction check passed"):

| Check | Result |
|---|---|
| `complete.py` on runs 1, 2 and 3 | 3,966 of 3,966 expected rows each; 0 missing, 0 unexpected, 0 duplicated |
| `harness.py --status` on runs 1, 2 and 3 | 0 problems each |
| `common/compare.py`, run 3 against runs 1 and 2 | Cases compared: 3,966. Agree: 3,966. Disagree: 0. Only in committed: 0. Only in ours: 0. Same verdict but different changed items: 15 (all race rows: which `race-N` entries landed differs by timing) |

Its race rows ran at 200 calls per case, RUN.md's default at `1ef318ed`; the committed race rows ran at 600. Every race control and plant still changed the read-only folder, and every race claim held. The default is now 600 (plan changes).

The reviewer recounted every number in README.md from the results files; all matched. Its review: https://github.com/chalkbadger/assay-private/pull/162#pullrequestreview-6535396587

## Versions checked

| Pin | Result |
|---|---|
| `node@sha256:57701ab7c5e907b8a28c043c4ae5dad66156fc2016bc05602f07d688cf2c0202` | pulled by digest |
| Installed tree (`npm ls --all` in `assay-fs-server:2.6.0`) | byte-identical to `setup/npm-ls.txt` |
| `setup/package-lock.json` | SHA-256 `0cd976b597b02d5afd6109c9e76580f50132f686100185b0c2911c49937ea9a6` |
| Image ids | different from ours, as expected for a local build (server `sha256:10f7c096…`, plant-ro `86a1b484…`, plant-rod `544169e5…`, plant-both `d1e5e310…`) |
| Client, host | `mcp==2.4.0`, Python 3.12.3, Docker 29.1.3, Linux 6.8; ext4 casefold available |

## What isn't committed

The reproduction's own `results-run3.jsonl` (SHA-256 `6400a5239a354fc752f5e3886a1066724875d562b47eedc3facb0a5a22ad6810`, 3,678,159 bytes) and its `compare.md` and `summary.md` aren't in this repository: the reproducer had no push access, by design. A copy of `results-run3.jsonl` and `versions.md` was saved to chalkbadger's private workspace before its computer was destroyed. The counts above are from its `check_repro.sh` output, as posted in its review.
