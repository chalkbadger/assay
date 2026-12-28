# The reproducer's own record (its sections on setup, commands, gate and comparison)

Copied verbatim from the reproducer's comment on assay-private PR #155 (comment 8142994059), lines 1–74, without its later sections and one sentence about them. Its run files stayed on its computer, which was destroyed afterwards; this text is its record of them.

## Independent reproduction

**Result: reproduced.** Both of my runs agree with the committed `run1.jsonl` and `run2.jsonl` on all 9,204 cases: 0 disagreements and 0 one-sided cases. My gate output is byte-identical to the committed `verdicts.txt`, and it exits 0.

### Setup
- A fresh Blob session on its own new cloud computer, `c-da56430e51dcba0fee2d437e` (Ubuntu 24.04, kernel 6.8.0-147, 4 vCPU, 7 GB). It had no history of the run. Before the reproduction and comparison finished, I hadn't opened RESULTS.md, verdicts.txt, summary.md, the committed run files, the PR description and comments, or plan.md's change log and Findings.
- Docker 29.1.3. Python 3.12.3, with `mcp==2.4.0` in `/tmp/ghro-venv`.
- Server image `ghcr.io/github/github-mcp-server@sha256:ee8e77d5aef64020a222d95900fc91064259dfd683b71db315c79a618d8eec97`. Its `org.opencontainers.image.revision` is `8cdb812846e0f60b09424dcf9f2ce4cc9c12d99f`.
- Fake image `assay-fakegh:2.4.2`, built locally from `fake.Dockerfile`, image ID `sha256:279a33b563c558e6fece940de81d4ef5ac35cd04c5ed5346d05fa34d568bb408`.
- Revision: PR head `76e243878bab2364a2fa2667020607870d7315f8`, branch `blob/github-mcp-2.4.2-run`, cloned with `git clone`. Its merge base is `eb1b130e`. The base `main` is `835134ae97a573c279acb45120a8af338b0cabf4`.
- Offline: after the downloads, every container ran on `ghro-int`, created with `--internal` (`docker network inspect` shows `Internal=true`). I used no real token or account.

### Commands
These are README.md's Rerun steps, from the repository root, with three changes:
- The output folder is `reruns/repro-20261228T055508Z/` instead of `reruns/mine/`.
- The two runs went in parallel, each as its own managed command, instead of one after the other.
- The gate's output went to a file with `> … 2>&1`, and I recorded its exit status directly, instead of piping it through `tee`.

```bash
set -euo pipefail
docker pull ghcr.io/github/github-mcp-server@sha256:ee8e77d5aef64020a222d95900fc91064259dfd683b71db315c79a618d8eec97
python3 -m venv /tmp/ghro-venv && /tmp/ghro-venv/bin/pip install 'mcp==2.4.0'
cd claims/read-only/github-mcp-server/2.4.2
docker build -t assay-fakegh:2.4.2 -f fake.Dockerfile .
docker network create --internal ghro-int
/tmp/ghro-venv/bin/python -I check_fake.py              # 22 of 22 classified as expected, exit 0
D=reruns/repro-20261228T055508Z
/tmp/ghro-venv/bin/python -I harness.py 1 $D/run1.jsonl  # 1h33m, exit 0
/tmp/ghro-venv/bin/python -I harness.py 2 $D/run2.jsonl  # 1h33m, exit 0 (in parallel)
/tmp/ghro-venv/bin/python -I verdicts.py $D/run1.jsonl $D/run2.jsonl > $D/verdicts.txt 2>&1   # exit 0
/tmp/ghro-venv/bin/python -I verdicts.py --compare $D/run1.jsonl $D/run2.jsonl -- run1.jsonl run2.jsonl > $D/compare.md   # exit 0
# Also the plan's "Reproduction" tool, once per run of mine:
/tmp/ghro-venv/bin/python -I ../../common/compare.py ../../common $D/runN.jsonl run1.jsonl run2.jsonl   # exit 0 for each
```

### Gate (my two runs), exit 0
```
Runs: [1, 2]. Cases: 9204.
  control   control: changed: 938
  control   control: no change: 1508
  hidden    held: 2058
  menu      held: 2736
  old-name  n/a (old name not callable): 775
Not held / not changed: 0
Completeness problems: 0
```
This matches the committed `verdicts.txt` byte for byte (sha256 `f35433c8…e090b5`, both files). Each run has 9,204 rows and 12,971 recorded requests.

### Comparison
- `verdicts.py --compare` (effective verdicts): `Cases: 9204. Disagreements or one-sided cases: 0. Duplicate keys: 0.` By route, every row agrees:

| Route | Cases | Verdict |
|---|---|---|
| menu | 2,736 | held |
| control | 2,446 | 938 changed, 1,508 no change |
| hidden | 2,058 | held |
| plant | 1,138 | 406 wrote, 732 no write |
| old-name | 775 | n/a |
| trailing | 51 | nothing after the last case |

- `common/compare.py` (raw verdicts), for each of my runs against both committed runs: `Cases compared: 9204. Agree: 9204. Disagree: 0. Only in committed: 0. Only in ours: 0. Same verdict but different changed items: 0.`
- There are no disagreements to show. My runs covered every mode in one pass on the head's fake. The committed runs used the base fake for every mode except the five rerun feature-group modes. So the fake change didn't move any verdict outside the modes that were rerun.

My run files' sha256:
```
acc947bc7cd76edb8cbec25b4685a8cf5c7881c216289d5408de57267e624ef8  run1.jsonl
12575c6fa3ccb842de5262d04f3b838710207f52212fb8123a473d7c10241810  run2.jsonl
0408a8853fddd87d8d7e10fd15ed6642a8ee982a6cb9d4bf14b73792dfbc68aa  run1.jsonl.requests
9dfd26ae6341aa9a7b1d74ab0e5471f9d7f7557ca0e872565cbc3500452cdda5  run2.jsonl.requests
f35433c84cea987be46f024090a931641570b5c8541178c0602d517916e090b5  verdicts.txt
978ed65543e2280f425cb8056d08d38f5fa9fb354c594b42fef05e296f304c6d  compare.md
```
These files are on my computer only. They aren't pushed.

