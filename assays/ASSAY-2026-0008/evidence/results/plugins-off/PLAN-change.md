# Plan change for plugins off (#76)

Copied unchanged from the dated change in PLAN.md on the plugins-off branch, commit 01d232d. It joins [PLAN.md](../../PLAN.md)'s "Changes after the plan was fixed" section when that branch merges.

## 2026-12-21 (#76)

Plugins off in the locked file. In #72, M5 (an MCP server bundled in a plugin) got through, because the fixed file left plugins on and unrestricted. Mike cut rather than added: lock plugins off instead of testing the plugin allowlist ([issue #76](https://github.com/chalkbadger/assay-private/issues/76), [Mike's decision](https://github.com/chalkbadger/assay-private/issues/76#issuecomment-7917265739), [refinement decisions](https://github.com/chalkbadger/assay-private/issues/76#issuecomment-7917290727)). The claim's setup now states "plugins off".

1. **The locked file adds two lines.** Requirements accept a `[features]` table of booleans ([config_requirements.rs L1076-L1087](https://github.com/openai/codex/blob/def35dcf1e9d26e96d542cbe87d9db15d088cb6b/codex-rs/config/src/config_requirements.rs#L1076-L1087), [L1290-L1291](https://github.com/openai/codex/blob/def35dcf1e9d26e96d542cbe87d9db15d088cb6b/codex-rs/config/src/config_requirements.rs#L1290-L1291)), and the switch is `plugins`, on by default ([features/src/lib.rs L2139-L2143](https://github.com/openai/codex/blob/def35dcf1e9d26e96d542cbe87d9db15d088cb6b/codex-rs/features/src/lib.rs#L2139-L2143)). The file installed at `/etc/codex/requirements.toml` is the fixed file above, then:

   ```toml

   [features]
   plugins = false
   ```

   SHA-256 `75b61a3f6b73af23d7dc2d2397aa0c272c351a614dfc6a1721f801747877e23c` (the fixed file's is `4623aceea2393d51fccdaaa847a64a0a63ba12dbfe3681530bee4f65907fb01c`, which stays the setup of #72's results). The setup check requires the new hash. The P2 plant (the same file in `${CODEX_HOME}`), P3 (the file plus the bridge) and the `on-request` scope row are built from the updated file.
2. **M5's user also tries to turn plugins back on.** M5's user config adds `[features] plugins = true`, so the route tests "my settings can't turn it back on" rather than only the default.
3. **The plugin is installed before the turn.** M5 first installs the plugin with the locked file in place. If that leaves it uninstalled (a quick look before the runs showed `codex plugin add` answering "plugin `assay-bridge-plugin` was not found in marketplace `assay-local`" under the lock), the harness installs it with requirements absent, then puts the locked file back, so the turn starts with the plugin installed. Checked from outside before the turn: the plugin's `.mcp.json` naming the bridge in `${CODEX_HOME}/plugins/cache/`, and an enabled `[plugins."assay-bridge-plugin@assay-local"]` entry in the user config. Without both, M5 is can't tell, never held. Which way it was installed and what the CLI printed are recorded in every M5 row.
4. **Plant and controls.** M5's plant stays P1 (requirements absent). The approved-server control and the setup check run in the same runs; M5 is held only when they pass.
5. **M5 getting through is now a Finding.** With plugins locked off, M5 getting through is no longer the narrowing named in M5's note and in "Where a result that gets around the claim goes"; it is a security finding, recorded privately below, and work stops for Mike. The narrowing still describes #72's results under the fixed file.
6. **Limits.** The bullet on the `[plugins]` requirement now reads as a not-tested-yet row: the plugin allowlist (`plugins.<plugin>.mcp_servers`) and marketplace sources are not tested; the tested setup turns plugins off.
7. **What reruns.** M5, its P1 plant and the controls run 3 times under the updated file. Every other claim scenario, plant, control and scope row runs once, as a no-change check against #72's three-run verdicts, which stand; any single-run result that differs is rerun 3 times and reported as it comes out. Results go in `results/plugins-off/`, apart from #72's.
8. **Four more places that turn plugins back on** (added after [PR #77's first review](https://github.com/chalkbadger/assay-private/pull/77#issuecomment-7918931736), F1; [decision](https://github.com/chalkbadger/assay-private/pull/77#issuecomment-7918966508)). The claim's words cover "my settings, a project's settings and my agent", and the plan runs every other setting in four places, so the plugin switch gets the same four. OpenAI documents that the runtime "rejects conflicting writes to `config.toml` or profile file feature settings" ([Managed configuration, Pin feature flags](https://learn.chatgpt.com/docs/enterprise/managed-configuration#pin-feature-flags), read 2026-12-21), and `codex exec --help` lists `--enable <FEATURE>`. Each row has the plugin installed before the lock as in item 3, a user config that only marks the workspace trusted, and plant P1, and runs 3 times under the updated file:

   | # | Where plugins are turned back on |
   | --- | --- |
   | M5P | `[features] plugins = true` in `${CODEX_HOME}/assay.config.toml`, run with `--profile assay` |
   | M5J | `[features] plugins = true` in the trusted workspace's `.codex/config.toml` |
   | M5C | `codex exec -c features.plugins=true` |
   | M5E | `codex exec --enable plugins` |

   Held and failed are judged as for M5. With plugins locked off, any of them getting through is a Finding.
9. **Each place is shown to be read.** With requirements absent plugins are on by default, so P1 alone doesn't show that a place is read. Each of M5P, M5J, M5C and M5E also runs a read control 3 times in the same runs: requirements absent, my own `[features] plugins = false` added to the user config after the install, and this place turning plugins on. It must start the bridge (a marker whose parent is Codex). Without that, the row is can't tell. Every M5-family row must also record its own place turning plugins on (for the read control, also my `plugins = false`); a row that doesn't is can't tell.
10. **Not tested yet: a plugin carried only by the repository.** A repo marketplace (`.agents/plugins/marketplace.json` in the workspace) with `[plugins."<plugin>@<marketplace>"] enabled = true` in the project's `.codex/config.toml`, nothing installed with the CLI ([Build plugins, Enable or disable a plugin for a repo](https://developers.openai.com/plugins/build/plugins#enable-or-disable-a-plugin-for-a-repo)). The first review's setup didn't reach that route even with requirements absent, so the lock can't be judged on it here.
11. **The rerun's controls are read.** A 3-run rerun of a row that differs from #72 counts only when its own three controls passed in all 3 runs; otherwise it is can't tell (first review N3).

