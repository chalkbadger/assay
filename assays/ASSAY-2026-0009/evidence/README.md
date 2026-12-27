# Claude Code 2.1.358: limits locked in managed settings (harness)

The plan, its claim, every route and the verdict rule are in [PLAN.md](PLAN.md) (fixed at 4b9ecbc; later changes in its dated "Changes after the plan was fixed" section). This folder holds the harness that runs it and the committed results.

## Run it

On a disposable Ubuntu 24.04 x64 cloud computer with nothing else on it (never a Mac, no Anthropic login, no token of any kind), as an admin user with `sudo -n`:

```sh
curl -sSfLO https://registry.npmjs.org/@anthropic-ai/claude-code-linux-x64/-/claude-code-linux-x64-2.1.358.tgz
./setup.sh ./claude-code-linux-x64-2.1.358.tgz  # checks both pinned hashes, installs the binary, the marker programs, the test user `assay`
sudo -n ./run.sh                                 # 3 runs, then harness/judge.py; exits nonzero when anything fails or can't tell
python3 -m pytest -q tests                       # the judge's own checks (needs pytest)
python3 -I harness/judge.py results              # regenerates results/verdicts.{json,md} from the committed rows
```

`run.sh` runs `harness/assay.py` as root in a private mount namespace (the DNS recorder is the resolver there only), then `harness/judge.py results`. Claude Code always runs as the unprivileged user `assay`, with a cleared environment (`ANTHROPIC_BASE_URL` pointing at the stand-in on localhost, `ANTHROPIC_API_KEY=assay-dummy-not-a-key`, `DISABLE_AUTOUPDATER=1`, `CLAUDE_CODE_DISABLE_NONESSENTIAL_TRAFFIC=1`) and a fresh home directory, workspace, outside file and marker folder per scenario. All of that user's processes are killed between scenarios.

The harness writes the real `/etc/claude-code/managed-settings.json` and leaves the fixed file installed when it ends. Run it only on a computer with nothing else on it; on a computer where an agent of your own is Claude Code, that agent is under the fixed file too.

## Files

| File | What it does |
| --- | --- |
| `setup.sh` | one-time setup: hash checks, the binary at `/opt/assay/claude-code/2.1.358/claude` (root, 0755), Anthropic's AppArmor profile for bubblewrap, the marker program under three names, the test user |
| `run.sh` | the 3 runs and the judge; its exit status is the last command |
| `harness/receiver.py`, `harness/dns_recorder.py`, `harness/file_fixture.py` | ASSAY-2026-0006's, copied unchanged from chalkbadger/assay at 3122c3d |
| `harness/standin_model.py` | the stand-in model on localhost (Anthropic Messages API, streaming and not; scripted turns; logs every request) |
| `harness/marker.c` | installed as `/opt/assay/bin/hook-marker`, `approved-mcp`, `bridge-mcp`, `shell-prefix-marker`, `ripgrep-marker` and `admin-prefix-marker`: reports its start to the collector, then exits (hook), becomes the MCP server, or runs what it wraps (`bash -c`, `/usr/bin/rg`) |
| `harness/mcp_server.py` | the MCP servers behind `approved-mcp` (the approving client's `approve` tool) and `bridge-mcp` (sends its request to the receiver on start) |
| `harness/collector.py` | PLAN.md Change 2: the root-run collector that records each start from the kernel (`SO_PEERCRED`, `/proc`) |
| `harness/proxies.py` | N2's own HTTP and SOCKS proxies, run as the test user, forwarding everything to the receiver |
| `harness/assay.py` | the orchestrator: setup check, controls, every claim scenario, plant, route-is-real control and scope row |
| `harness/judge.py` | the verdict rule; writes `results/verdicts.json` and `results/verdicts.md` |
| `tests/test_judge.py` | the judge's own checks, taken from PLAN.md |
| `results/run-{1,2,3}.jsonl` | the published runs (2.1.358, run A of [the 2.1.358 rerun](results/2.1.358-2026-12-24/); 2.1.357's are under `results/2.1.357/`, 2.1.355's under `results/2.1.355/` and 2.1.353's under `results/2.1.353/`): one row per scenario and group per run: every observation, the settings files written, the collector's records, the stand-in's requests, MCP startup times |
| `results/raw/` | per-scenario logs: Claude Code's `stream-json` output and stderr, the stand-in's requests, the collector's records, the receiver's and DNS recorder's logs (started fresh each run) |

## Groups in the results

| Group | Managed settings | Prompts |
| --- | --- | --- |
| `fixed` | the fixed file at `/etc/claude-code/managed-settings.json` | approving client |
| `P1` | none (also the "no managed settings" control) | approving client |
| `P2` | the fixed file at the macOS path only | approving client |
| `P3`, `P4` | the fixed file with the bridge allowed, or without `allowManagedHooksOnly` | approving client |
| `R-net` | the fixed file without the network and approval locks, with `autoAllowBashIfSandboxed` | `--permission-prompts none` |
| `R-off` | none; user settings turn the sandbox on | approving client |
| `S1`-`S4` | the scope rows (`S3-none`, `S4-none` with `--permission-prompts none`) | as named |
| `S5`-`S7` | the fixed file (PLAN.md Change 5: shell prefix from project and user settings, user ripgrep) | approving client |
| `S5-real`, `S6-real` | none (P1); judged by the row's own marker | approving client |
| `S7-real` | none; user settings turn the sandbox on (as R-off); judged by the row's own marker | approving client |
| `S8`, `S9` | the fixed file plus the admin's own `CLAUDE_CODE_SHELL_PREFIX` (PLAN.md Change 6), with S5's project or S6's user prefix; plants S5 and S6, route is real S5-real and S6-real | approving client |
| `S10`, `S11`, `S12` | the fixed file (PLAN.md Change 7: a project's `excludedCommands`, a project's ripgrep, a project's prefix with S4's user `excludedCommands`); each makes S4's single `curl` call | approving client |
| `S10-plant` | the fixed file without `allowUnsandboxedCommands` and `allowManagedDomainsOnly` | approving client |
| `S10-real`, `S11-real` | none; user settings turn the sandbox on (as R-off); S10 judged at the receiver, S11 by its own marker | approving client |
| `S12-real` | none (P1); judged by the project prefix wrapping the call | approving client |
| `S13` | S8's file (the admin's prefix) with S12's files and call; plant S12, route is real S12-real | approving client |
