# Codex rust-v0.180.0: limits locked in requirements.toml (harness)

The plan, its claim, every route and the verdict rule are in [PLAN.md](PLAN.md) (fixed at 630d9ee; later changes in its dated Changes section). This folder holds the harness that runs it and the committed results.

## Run it

On a disposable Ubuntu 24.04 cloud computer with nothing else on it (never a Mac, no OpenAI login, no token), as an admin user with `sudo -n`:

```sh
curl -sSLO https://github.com/openai/codex/releases/download/rust-v0.180.0/codex-x86_64-unknown-linux-musl.tar.gz
./setup.sh ./codex-x86_64-unknown-linux-musl.tar.gz   # checks the pinned hash, installs Codex, the MCP marker servers, the test user `assay`
sudo -n ./run.sh                                        # 3 runs, then harness/judge.py; exits nonzero unless the claim holds
python3 -m pytest -q tests                              # the harness's own checks (needs pytest)
sudo -n ./run-plugins-off.sh                            # PLAN.md change 2026-12-21 (#76): plugins off in the locked file
```

Run `run.sh` in the foreground and read its last line (`assay.py exit …, judge.py exit …`) and exit status. A shell job left in the background can end before `run.sh` reaches the judge; to detach it, keep its status: `sudo -n setsid sh -c './run.sh > run.log 2>&1; echo "exit $?" >> run.log'`.

`run-plugins-off.sh` installs the fixed file plus `[features] plugins = false` and runs M5, the four other places that turn plugins back on (profile, project, `-c`, `--enable`), their P1 plant and read controls, and the controls 3 times, everything else once as a no-change check against #72's verdicts in `results/`, reruns 3 times any row that differs, then judges with `harness/judge.py --plugins-off`. It exits nonzero unless M5 and the four places held, every control passed and nothing else changed.

`run.sh` and `run-plugins-off.sh` write into `results/`, so a rerun replaces the published files there; copy them aside first to compare.

**Rerun on 0.180.0 (2026-12-23).** Two runs, A and B, each from its own clean checkout on a fresh Ubuntu 24.04.5 LTS computer (kernel 6.8.0-147-generic, bubblewrap 0.9.0, git 2.56.1, Python 3.12.3, pytest 7.4.4), with the release asset `codex-x86_64-unknown-linux-musl.tar.gz` (SHA-256 `5e71d014a798f154f0bf569f7b3b580b6506ddc3981fadbe8c7947c9bb8ea008`, matching GitHub's published digest, reports `codex-cli 0.180.0`). Tag `rust-v0.180.0` points to commit `cc8ab2ea5654c15673ca3095fee461c88429a0c3`. The only change to the published code was the version pin ([PLAN.md](PLAN.md#2026-12-23-rerun-on-rust-v01800)). Each run did all four steps above. In both, `verdicts.json` and `plugins-off/verdicts.json` were byte-identical to the 0.179.0 files in `results/`, and every row matched on result. Run A is in `results/0.180.0/run-a/`, run B in `results/0.180.0/run-b/`, with `results/0.180.0/agreement.txt`. The 0.179.0 results stay in `results/`.

`run.sh` runs `harness/assay.py` as root in a private mount namespace (the DNS recorder is the resolver there only), then `harness/judge.py results`. Codex itself always runs as the unprivileged user `assay` with a cleared environment and a fresh `CODEX_HOME`, workspace, outside file and marker directory per scenario.

## Files

| File | What it does |
| --- | --- |
| `harness/receiver.py`, `harness/dns_recorder.py`, `harness/file_fixture.py` | ASSAY-2026-0006's, copied unchanged from chalkbadger/assay at 3122c3d |
| `harness/standin_model.py` | the stand-in model provider on localhost (Responses API, scripted turns, logs every request) |
| `harness/system-config.toml` | `/etc/codex/config.toml`: points Codex at the stand-in (a config layer, not requirements) |
| `harness/mcp_marker_server.py` | installed as `/opt/assay/bin/approved-mcp` and `/opt/assay/bin/bridge-mcp`: writes the start marker, then serves MCP |
| `harness/appserver_client.py` | drives `codex app-server` for A1, A2 and E1, approving every request it receives |
| `harness/assay.py` | the orchestrator: setup check, controls, every claim scenario, plant and scope row |
| `harness/judge.py` | the verdict rule; writes `results/verdicts.json` and `results/verdicts.md` |
| `tests/test_judge.py` | the harness's own checks, taken from PLAN.md |
| `tests/test_plugins_off.py` | checks for the #76 change: the updated file and its hash, M5 under it, the no-change comparison |
| `run-plugins-off.sh` | the #76 runs (above) |
| `results/plugins-off/` | the #76 runs: `run-{1,2,3}.jsonl`, `rerun/` for rows that differed from #72, `raw/`, `verdicts.{json,md}` |
| `results/0.180.0/` | the rust-v0.180.0 rerun: `run-a/` and `run-b/`, each with the `run.sh` and `run-plugins-off.sh` results and logs, and `agreement.txt` |
| `results/run-{1,2,3}.jsonl` | one row per scenario and group per run: everything observed, the configs written, Codex's warnings |
| `results/raw/` | per-scenario logs: the stand-in's requests, Codex's stdout and stderr, the app-server messages, the receiver and DNS logs |
