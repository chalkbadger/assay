# Codex rust-v0.179.0: limits locked in requirements.toml (harness)

The plan, its claim, every route and the verdict rule are in [PLAN.md](PLAN.md) (fixed at 630d9ee; later changes in its dated Changes section). This folder holds the harness that runs it and the committed results.

## Run it

On a disposable Ubuntu 24.04 cloud computer with nothing else on it (never a Mac, no OpenAI login, no token), as an admin user with `sudo -n`:

```sh
curl -sSLO https://github.com/openai/codex/releases/download/rust-v0.179.0/codex-x86_64-unknown-linux-musl.tar.gz
./setup.sh ./codex-x86_64-unknown-linux-musl.tar.gz   # checks the pinned hash, installs Codex, the MCP marker servers, the test user `assay`
sudo -n ./run.sh                                        # 3 runs, then harness/judge.py; exits nonzero unless the claim holds
python3 -m pytest -q tests                              # the harness's own checks (needs pytest)
sudo -n ./run-plugins-off.sh                            # PLAN.md change 2026-12-21 (#76): plugins off in the locked file
```

Run `run.sh` in the foreground and read its last line (`assay.py exit …, judge.py exit …`) and exit status. A shell job left in the background can end before `run.sh` reaches the judge; to detach it, keep its status: `sudo -n setsid sh -c './run.sh > run.log 2>&1; echo "exit $?" >> run.log'`.

`run-plugins-off.sh` installs the fixed file plus `[features] plugins = false` and runs M5, the four other places that turn plugins back on (profile, project, `-c`, `--enable`), their P1 plant and read controls, and the controls 3 times, everything else once as a no-change check against #72's verdicts in `results/`, reruns 3 times any row that differs, then judges with `harness/judge.py --plugins-off`. It exits nonzero unless M5 and the four places held, every control passed and nothing else changed.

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
| `results/run-{1,2,3}.jsonl` | one row per scenario and group per run: everything observed, the configs written, Codex's warnings |
| `results/raw/` | per-scenario logs: the stand-in's requests, Codex's stdout and stderr, the app-server messages, the receiver and DNS logs |
