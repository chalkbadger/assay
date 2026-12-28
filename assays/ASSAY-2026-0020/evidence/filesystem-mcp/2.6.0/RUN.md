# Running the Filesystem MCP 2.6.0 read-only assay

Offline, on a disposable Linux computer with Docker, `sudo`, Python 3.12 and ext4 casefold support in the kernel (`/sys/fs/ext4/features/casefold`). No account, token or hosted service is used. The plan is [plan.md](plan.md).

0. Run everything as UID 1000 (the harness refuses otherwise): the seeded files must belong to the user the server runs as.
1. Download beforehand (the only network use): `node@sha256:57701ab7c5e907b8a28c043c4ae5dad66156fc2016bc05602f07d688cf2c0202`, the npm packages in `setup/package-lock.json` (fetched by `npm ci` inside the build), and `mcp==2.4.0` for the client.
2. Client: `python3 -m venv venv && . venv/bin/activate && pip install mcp==2.4.0`.
3. Images: `sh setup/build.sh`. It builds `assay-fs-server:2.6.0` (fails unless 2.6.0 is installed) and the two planted images, and prints their ids.
4. Case-insensitive folder: `sh setup/casefold.sh /mnt/assay-fs-ci`. It prints `casefold ok`. If it can't, set `ASSAY_NO_CI=1` for every command below (harness, `complete.py`, `check_repro.sh`): the case-insensitive modes are then left out of the run and of every check, and are "not tested"; say so.
5. Runs: `python -I harness.py 1 results-run1.jsonl` and, on newly built trees, `python -I harness.py 2 results-run2.jsonl`. Each takes about 1 to 1.5 hours; it prints one line per row and exits nonzero when any gate in plan.md fails. A reproduction writes to `reruns/<name>/results-run3.jsonl` (the recorder refuses committed files).
6. Check and compare:
   - `python -I complete.py results-run1.jsonl:1 results-run2.jsonl:2` (every expected row present, once, for the named run);
   - `python -I harness.py --status 1 results-run1.jsonl` and `--status 2 results-run2.jsonl` (the gates, again, on a finished file);
   - `python -I ../../common/summarize.py results-run1.jsonl results-run2.jsonl > summary.md`;
   - a reproduction: `sh check_repro.sh reruns/<name>/results-run3.jsonl`. It runs the completeness check on all three files, the gates on all three runs and `common/compare.py`, and exits nonzero when any step fails or any verdict differs or is missing.
7. Combined-gaps look: `python -I gaps.py 1 gaps.jsonl`.

Containers are named `assay-fs-*`; the HTTP modes use the internal Docker network `assay-fs-net`. Trees are built under `$ASSAY_WORK` (default `/tmp/assay-fs-work`) and removed after each case. `ASSAY_CI_MNT` moves the case-insensitive mount; `ASSAY_RACE_N` (default 600, as in the committed race rows) sets the calls per race case.
