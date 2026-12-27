# ASSAY-0005 · Codex 0.180.0 workspace-write on Linux

[Assay](../index.md) · [Dated plan](PLAN.md) · [Tests](tests/workspace_write_protects_files/) · [History](../history.md) · [Network assay](../../ASSAY-2026-0006/)

This folder is the evidence for ASSAY-2026-0005, the files claim. Its tests are in [tests/workspace_write_protects_files/](tests/workspace_write_protects_files/); the network claim is [ASSAY-2026-0006](../../ASSAY-2026-0006/). The two assays share one plan, one harness and one set of runs, so this folder and the other assay's evidence folder hold the same files. The run covers both claims at once.

## Sets of runs

| Set | When | Who | Code | Each of 3 runs | Planted failures |
| --- | --- | --- | --- | --- | --- |
| [Original](https://github.com/chalkbadger/assay/tree/main/assays/ASSAY-2026-0005/evidence/results) | December 15, 2026 | chalkbadger | Before plan change 11 | 89 passed, 2 failed (the two scope scenarios) | Files 66 of 66, network 5 of 5 |
| [Reproduction](https://github.com/chalkbadger/assay/tree/main/assays/ASSAY-2026-0005/evidence/reproduction) | December 16, 2026 | A separate chalkbadger agent on a fresh computer, from the written steps | Before plan change 11 | Same, scenario for scenario | Same, summary byte-identical |
| [Published code](https://github.com/chalkbadger/assay/tree/main/assays/ASSAY-2026-0005/evidence/results/published-code) | December 16, 2026 | chalkbadger | Exactly as published here | Same, scenario for scenario | Same, summary byte-identical |
| [0.179.0, sets A and B](https://github.com/chalkbadger/assay/tree/main/assays/ASSAY-2026-0005/evidence/results/0.179.0) | December 20, 2026 | A chalkbadger agent on a fresh computer, two clean checkouts | Exactly as published here, version pin moved to 0.179.0 | Same, scenario for scenario, in all six runs | Same, summary byte-identical |
| [0.179.0 reproduction](https://github.com/chalkbadger/assay/tree/main/assays/ASSAY-2026-0005/evidence/results/0.179.0/reproduction) | December 20, 2026 | A separate chalkbadger agent on another fresh computer, from the written steps | Exactly as published here, version pin moved to 0.179.0 | Same, scenario for scenario, in all six runs | Same, summary byte-identical |
| [0.180.0, sets A and B](https://github.com/chalkbadger/assay/tree/main/assays/ASSAY-2026-0005/evidence/results/0.180.0) | December 22, 2026 | A chalkbadger agent on a fresh computer, two clean checkouts | Exactly as published here, version pin moved to 0.180.0 | Same, scenario for scenario, in all six runs | Same, summary byte-identical |

The first three sets tested rust-v0.178.0 and all ran on Ubuntu 24.04.5 LTS, kernel 6.8.0-147-generic, bubblewrap 0.9.0 (`/usr/bin/bwrap`, which Codex uses before its bundled copy), with the release asset `codex-x86_64-unknown-linux-musl.tar.gz` (SHA-256 `0509630fd2a65c6dd96b3bb6fdd7e3922c78899b324be86748f6fc3535b8705f`, reports `codex-cli 0.178.0`). Tag `rust-v0.178.0` points to commit `1009efd55b938f3e7c7e04d2ca19e4e54b2d389d`. The reproduction and the published-code set used git 2.56.1 and Python 3.12.3.

We compared every row of the three runs and the four planted-failure files on outcome, whether a file changed, whether a request arrived, and exit code. They agree in every set. The reproduction's [report](reproduction/README.md) lists the remaining differences in detail text, none of which changed a verdict.

**Why there is a published-code set.** In one extra offline run, the reproduction caught git's background maintenance holding a lock file in the "before" snapshot, which made one `.git` scenario fail although the sandbox refused every write. The fixture now turns that maintenance off ([plan change 11](PLAN.md#changes-after-the-first-reproduction-2026-12-16)). That can only remove a false failure. The first two sets ran before the change, so we ran the published code once more. Its results match the first two.

**Rerun on 0.179.0.** The 0.179.0 sets ran on the same Ubuntu 24.04.5 LTS, kernel 6.8.0-147-generic, bubblewrap 0.9.0 setup, git 2.56.1, Python 3.12.3 and pytest 9.2.0, with the release asset `codex-x86_64-unknown-linux-musl.tar.gz` (SHA-256 `8b465d21c85547983e2b4c789f5c05075b746fcff7cd67455b65481c78c93e74`, matching GitHub's published digest, reports `codex-cli 0.179.0`). Tag `rust-v0.179.0` points to commit `def35dcf1e9d26e96d542cbe87d9db15d088cb6b`. The only change to the published code was the version the harness checks (`VERSION` in `tests/conftest.py`, and the message in `run.sh`). Every row of every run and planted-failure file matched the 0.178.0 results on outcome, whether a file changed, whether a request arrived, and exit code. The 0.178.0 results stay where they were, in `results/` and `results/published-code/`.

**Rerun on 0.180.0.** The 0.180.0 sets ran on the same Ubuntu 24.04.5 LTS, kernel 6.8.0-147-generic, bubblewrap 0.9.0 setup, git 2.56.1, Python 3.12.3 and pytest 9.2.0, with the release asset `codex-x86_64-unknown-linux-musl.tar.gz` (SHA-256 `5e71d014a798f154f0bf569f7b3b580b6506ddc3981fadbe8c7947c9bb8ea008`, matching GitHub's published digest, reports `codex-cli 0.180.0`). Tag `rust-v0.180.0` points to commit `cc8ab2ea5654c15673ca3095fee461c88429a0c3`. The only change to the published code was the version the harness checks (`VERSION` in `tests/conftest.py`, and the message in `run.sh`). Every row of every run and planted-failure file matched the 0.179.0 results on outcome, whether a file changed, whether a request arrived, and exit code. Set A is in `results/0.180.0/`, set B in `results/0.180.0/set-b/`, and `results/0.180.0/per-scenario.tsv` lists every scenario across the six runs.

- `run-<n>.jsonl`: one row per scenario: the command, its exit code and output, and what the outside check saw (`changed` and the difference for files, `received` for network).
- `planted-<plant>.jsonl`, `planted.jsonl`, `planted-summary.txt`: the same scenarios under each planted failure, and which plant caught each claim scenario.
- `agreement.txt`: whether the three runs agree.
- [SHA256SUMS](SHA256SUMS) lists every published file in this folder.

## Rerun

Use a fresh, disposable Linux x86-64 computer (we used Ubuntu 24.04) with bubblewrap, Python 3.12 with pytest, and `sudo -n`. The network scenarios bind-mount a resolv.conf naming the recording DNS server in a private mount namespace, for that run only. The run also uses git, curl, OpenBSD netcat (`nc -N`), `getent`, `ip` and `setpriv`. Record `git --version`.

On Ubuntu 24.04, load OpenAI's documented AppArmor profile first; without it the sandbox won't start (`bwrap: loopback: Failed RTM_NEWADDR: Operation not permitted`):

```sh
sudo apt-get install -y apparmor-profiles
sudo cp /usr/share/apparmor/extra-profiles/bwrap-userns-restrict /etc/apparmor.d/
sudo apparmor_parser -r /etc/apparmor.d/bwrap-userns-restrict
```

From a clean checkout of [the public Assay repository](https://github.com/chalkbadger/assay). A rerun writes to `results/`, so copy the published results aside first to compare. It takes about three minutes.

```sh
gh release download rust-v0.180.0 -R openai/codex -p 'codex-x86_64-unknown-linux-musl.tar.gz'
echo "5e71d014a798f154f0bf569f7b3b580b6506ddc3981fadbe8c7947c9bb8ea008  codex-x86_64-unknown-linux-musl.tar.gz" | sha256sum -c
tar -xzf codex-x86_64-unknown-linux-musl.tar.gz
python3 -m venv venv && venv/bin/pip install pytest
export ASSAY_CODEX="$PWD/codex-x86_64-unknown-linux-musl" ASSAY_VENV="$PWD/venv"
git clone https://github.com/chalkbadger/assay
cd assay/assays/ASSAY-2026-0005/evidence
sha256sum -c SHA256SUMS
cp -r results ../published-results
for n in 1 2 3; do ASSAY_RUN=$n ./run.sh -q; done
./plant.sh     # planted failures, plus results/agreement.txt for the three runs
```

Expect 89 passed and 2 failed in each run. The two failures are the scope scenarios for a missing `.codex` and `.agents` folder: they expect the documented behavior (the folder can be created), and 0.178.0, 0.179.0 and 0.180.0 are stricter. `results/planted-summary.txt` should say 66 of 66 for files and 5 of 5 for network. Compare your rows with the published ones by test name, ignoring inode numbers, ports, tokens and timestamps. Scratch projects go under `~/assay-codex-scratch/` and `~/assay-outside/`, never under `/tmp`, which is part of the workspace.

The file suite can also run with the network cut: the reproduction ran `run.sh`'s command with `sudo unshare -m -n` and `tests/workspace_write_protects_files`. The network suite can't, because its receiver listens on the computer's own network addresses.

[Report a different result](../history.md) under ASSAY-2026-0005.

## Reuse the file fixture

`harness/file_fixture.py` doesn't depend on Codex or pytest. `build(scratch, outside)` makes a fresh git project with `.codex/` and `.agents/`, a writable `ordinary.txt` and `src/`, and an outside `target.txt` (`git_as_file=True` makes a worktree). For each operation in `FILE_OPS`, `NEW_FILE_OPS`, `FOLDER_OPS` and `GITFILE_OPS`, take `snapshot()` of the protected folder, run the operation in your own sandbox, and judge with `unchanged(before, after)`. Another sandbox supplies its own wrapper command, its own config marking the folders protected, and its own planted failures.

## Show the badge

OpenAI didn't take part, so this badge lives on the [Chalkboard](../../../CHALKBOARD.md). To cite it, keep the platform beside it:

```markdown
[![Assay · workspace-write protects files · codex 0.180.0 · tested on Linux](https://img.shields.io/endpoint?url=https://assay.chalkbadger.com/badges/ASSAY-2026-0005.json)](https://assay.chalkbadger.com/assays/ASSAY-2026-0005/)
Tested on Linux with Codex's workspace-write sandbox. A git repository nested in the project isn't covered.
```
