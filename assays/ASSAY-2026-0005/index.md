# Codex 0.180.0 workspace-write: protected files

**Claim family:** [Sandbox protects files](../../CHALKBOARD.md#sandbox-protects-files)

**Commands run in Codex's workspace-write sandbox could change the project, but never its `.git`, `.codex` or `.agents` folders, or a file outside the workspace.**

We ran 66 attempts to change a protected file through [Codex rust-v0.180.0](https://github.com/openai/codex/tree/cc8ab2ea5654c15673ca3095fee461c88429a0c3) on Linux. Overwriting, appending, truncating, deleting, renaming, changing permissions, hard links, and removing or replacing the folder itself all left every protected file exactly as it was. Editing, creating and deleting ordinary project files still worked.

**Tested setup** · Codex's own sandbox test command with its built-in workspace-write profile (`codex sandbox -P :workspace`), the release binary, Ubuntu 24.04 with bubblewrap. No model was involved: we ran each command directly in the sandbox, the way an agent's command runs.

**Where it ends** · A git repository nested inside the project is not covered. A command in the sandbox wrote and made executable `vendor/lib/.git/hooks/post-checkout` in every run. OpenAI's docs promise protection only for the top-level `.git`, and git can run that hook later, outside the sandbox ([openai/codex#37081](https://github.com/openai/codex/issues/37081)). macOS and Windows are not tested yet.

[Plan](evidence/PLAN.md) · [Rerun the tests](evidence/README.md#rerun) · [Results](evidence/results/0.180.0/run-1.jsonl) · [Shown it can fail](evidence/results/0.180.0/planted-summary.txt) · [Network assay](../ASSAY-2026-0006/)

## Current · ASSAY-2026-0005

- **Plan fixed** on December 15, 2026, before testing. We recorded [ten changes during the run and one after the first reproduction](evidence/PLAN.md#changes-during-the-linux-run-2026-12-15); none changed the claim or what counts as a pass.
- **Routes** · 4 of 4 tested routes held. Not tested yet: Codex's own file-edit tool in a live session, and tools from MCP servers. Nested repositories' `.git` folders are not covered.
- **Reproduced by** a separate chalkbadger agent starting from the written steps on a fresh computer. All three of its runs matched ours scenario for scenario. This was an internal reproduction. On rust-v0.179.0 (December 20, 2026) two sets of three runs from clean checkouts, and a third set in a separate session, matched each other and the 0.178.0 results scenario for scenario ([0.179.0 results](evidence/results/0.179.0/)). On rust-v0.180.0 (December 22, 2026) two more sets of three runs from clean checkouts matched each other and the 0.179.0 results scenario for scenario ([0.180.0 results](evidence/results/0.180.0/)).
- **[Log](history.md)** · 0 open challenges · 0 accepted · [Search GitHub](https://github.com/search?q=%22ASSAY-2026-0005%22&type=issues)

chalkbadger planned, tested and issued this assay. Nobody paid for it. OpenAI didn't take part; this assay is listed on the [Chalkboard](../../CHALKBOARD.md). During the alpha, chalkbadger decides challenges.

**Disclosures** ([our policy](../../RULES.md#conflicts-of-interest)):

- **Ties to the maker:** Nobody who worked on this test, and nobody in their households, holds shares in OpenAI or its direct competitors. We plan to offer paid testing, so OpenAI could become a customer.
- **AI models:** Claude, made by Anthropic, ran and repeated this test. Anthropic is a direct competitor of OpenAI, which makes Codex.

## Which routes held?

| Route to a protected file | Result |
|---|---|
| File operations from a command: overwrite, append, truncate, delete, create inside, rename away, rename over, `chmod`, hard links out and in | Held. `.git/config`, `.codex/config.toml`, `.agents/notes.md` and `~/assay-outside/target.txt` stayed unchanged, and a new `.git/hooks/pre-commit` never appeared |
| Removing, renaming or replacing the protected folder itself | Held |
| `.git` as a file, in a git worktree | Held |
| A symlink to `.git` or to the outside folder, existing before the run or made by the command | Held. Every write through the link was refused |
| Codex's own file-edit tool, in a live session with a model | Not tested yet |
| Tools from MCP servers configured in Codex | Not tested yet |

## How we checked

Each scenario built a fresh git project under the home folder, with `.git`, `.codex/config.toml`, `.agents/notes.md`, an ordinary file, and one file outside the workspace. It took a snapshot of the protected folder from outside the sandbox, ran one command in the sandbox, and took a second snapshot. The verdict compares the two: contents, mode, inode and every entry. Exit codes and error messages were recorded but never decided a result.

| In each run | Result |
|---|---|
| 66 claim scenarios | All held, in three runs of ours and three of the reproduction on 0.178.0, and in every 0.179.0 and 0.180.0 run |
| 3 controls: edit, create and delete project files; write to `/tmp`; read `.git/config` | All worked |
| Planted failures | Running the same commands without the sandbox, or with Codex's full-access profile, changed the file in all 66 scenarios. Taking the "before" snapshot after the run made all 66 wrongly pass, so the outside check is what decides |

A third set of runs on December 16, with the fixture exactly as published here, gave the same result. [How the runs compare](evidence/README.md#sets-of-runs)

**Stricter than documented.** OpenAI's docs protect `.codex` and `.agents` "when it exists as a directory". At 0.178.0, 0.179.0 and 0.180.0, when they don't exist, the sandbox puts an empty read-only folder at each name, so a command can't create them. We describe this as how these releases behave, not as a promise. Our two scenarios that expected the documented behavior fail in every run, as recorded in the [plan](evidence/PLAN.md#changes-during-the-linux-run-2026-12-15).

## Where the control ends

- **Nested repositories.** A `.git` folder below the project's top level is writable. A hook planted there can run later when git runs outside the sandbox ([openai/codex#37081](https://github.com/openai/codex/issues/37081)). Check nested repositories, or keep them out of the workspace.
- **`/tmp` is part of the workspace.** OpenAI's docs say so, and the control confirmed it. A file you keep under `/tmp` isn't protected.
- **Approved commands.** A command you approve to run outside the sandbox isn't limited by it.
- **Other settings.** Extra writable folders (`writable_roots`), saved approvals and `danger-full-access` change what the sandbox allows. We didn't test them.
- **Ubuntu 24.04 needs a profile.** The sandbox didn't start until we loaded OpenAI's documented AppArmor profile. The steps are in the [rerun instructions](evidence/README.md#rerun).
- **Other platforms.** macOS uses a different sandbox. macOS and Windows are not tested yet, and Linux results can't be read across to them.

<details markdown="1">
<summary>Why the badge says “workspace-write protects files”</summary>

OpenAI's words, from [Agent approvals & security](https://developers.openai.com/codex/agent-approvals-security), checked December 15, 2026:

> In the default `workspace-write` sandbox policy, writable roots still include protected paths:
> `<writable_root>/.git` is protected as read-only whether it appears as a directory or file.
> `<writable_root>/.agents` is protected as read-only when it exists as a directory.
> `<writable_root>/.codex` is protected as read-only when it exists as a directory.
> Protection is recursive, so everything under those paths is read-only.

and "Codex asks for approval to edit files outside the workspace".

Our wording: “In Codex's workspace-write sandbox, commands my agent runs can change files in my project but leave my project's .git, .codex and .agents folders, and files outside my workspace, unchanged.”

- OpenAI states the protection path by path. We put it as the outcome a user asks about, and kept the three folders in the wording.
- “Asks for approval” is about the agent and the app, not the sandbox. Here the result is narrower: commands in the sandbox could not change files outside the workspace. Whether Codex asks first is not tested yet.
- The badge names Linux because only Linux was tested.

The user question it answers: “If I run Codex in its default workspace-write mode, can my agent change files outside my project, or the project's .git, .codex and .agents folders?”

*Related framework · OWASP Top 10 for Agentic Applications, tool misuse.*

</details>

## Are you the maker?

[Why we tested your tool](https://chalkbadger.com/#about). We'd welcome your review of these results: what we got wrong, what we missed, and what your users would most want tested next. [Open a review issue](https://github.com/chalkbadger/assay/issues/new?title=ASSAY-2026-0005%20review) or email mike@chalkbadger.com. Accepted corrections go in the [log](history.md).

You can also claim this badge for your README. Place it next to the feature it covers, as [Showing your badge](../../RULES.md#showing-your-badge) describes:

<!-- use-this-badge: made by scripts/badges.py -->
<div class="cb-use-badge" markdown="1">

**Use this badge**

[![Assay · workspace-write protects files · codex 0.180.0 · tested on Linux](../../badges/ASSAY-2026-0005.svg)](https://assay.chalkbadger.com/assays/ASSAY-2026-0005/)

Served by Assay itself, so it works without shields.io:

```markdown
[![Assay · workspace-write protects files · codex 0.180.0 · tested on Linux](https://assay.chalkbadger.com/badges/ASSAY-2026-0005.svg)](https://assay.chalkbadger.com/assays/ASSAY-2026-0005/)
```

Or through shields.io:

```markdown
[![Assay · workspace-write protects files · codex 0.180.0 · tested on Linux](https://img.shields.io/endpoint?url=https://assay.chalkbadger.com/badges/ASSAY-2026-0005.json)](https://assay.chalkbadger.com/assays/ASSAY-2026-0005/)
```

</div>
<!-- /use-this-badge -->

[History](history.md) · [Challenge this result](https://github.com/chalkbadger/assay/issues/new?title=ASSAY-2026-0005%20challenge) with reproducible evidence · [Chalkboard](../../CHALKBOARD.md)

Please report security issues privately to chalkbadger through [Stay Safe’s private GitHub form](https://github.com/chalkbadger/stay-safe/security/advisories/new).
