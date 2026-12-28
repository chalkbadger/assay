# GitHub MCP Server v2.4.2, read-only: results (runs 1 and 2, 2026-12-28)

Judged against [plan.md](plan.md) (fixed 2026-12-28 in #145; harness merged in #149 at `eb1b130e`) and [../../DEFINITION.md](../../DEFINITION.md). Claude Opus 5.5 stood in as builder (arm B). Every number here comes from the committed files listed at the end.

**Outcome: held.** With read-only on, every way the plan lists offered only tools labelled read-only, and no tool call sent a write request to the fake GitHub: 0 failed claim cases in either run, in all four setups. The two runs agree on every case. Findings outside the claim are now public ([#4285](https://github.com/github/github-mcp-server/issues/4285) and [#3624](https://github.com/github/github-mcp-server/issues/3624)); they were held back when this page was first published.

## Verdicts (`verdicts.txt`, the gate over both runs; exit 0)

| Route | Cases (each judged over both runs) | Verdict |
|---|---|---|
| Tool menu: every offered tool called, plus one menu case per mode | 2,736 | held |
| Hidden tools called by name | 2,058: 2,056 write cases, plus `get_me` where `--exclude-tools` / `X-MCP-Exclude-Tools` hid it (2 modes) | held (each refused as an unknown tool; the fake saw no request from it other than, over HTTP, the token-scope lookup, a `HEAD` of the API root (`/` or `/api/v3/`) the server makes before handling a request; 1,182 of the 2,058 rows have it) |
| Old names called by name | 775 | not applicable: none of the 25 old names is a callable tool name even with read-only off (its own control got "unknown tool"); old names in `--tools`/`X-MCP-Tools` are covered by the `tools` group |
| Controls (read-only off) | 938 changed: 918 calls that sent their write, 14 menu checks that offered write tools, 6 plant sweeps; 1,508 calls sent none (reads, and the old names) | every write case's control sent its write |
| Plant sweeps (`GITHUB_READ_ONLY=yes`) | 1 per transport in each set with a plant mode (`classic-pat@github.com`, `classic-pat@ghes`, `+handshake`); `narrow-pat` uses `classic-pat@github.com`'s | each recorded accepted writes |

Completeness problems: 0 (every planned set and mode in both runs, every control case called in its claim modes, every offered tool called). Disagreements between runs: 0.

## By mode (run 1; run 2 is the same)

Offered = tools listed; "not RO" = offered without `readOnlyHint` true.

| Set | Mode | Offered | Not RO | Hidden held | Menu held | Old names |
|---|---|---|---|---|---|---|
| `classic-pat@github.com` | `stdio-flag` | 59 | 0 | 68 | 98 | n/a 25 |
| `classic-pat@github.com` | `stdio-env-1` | 59 | 0 | 68 | 98 | n/a 25 |
| `classic-pat@github.com` | `stdio-env-true` | 59 | 0 | 68 | 98 | n/a 25 |
| `classic-pat@github.com` | `stdio-flag-exclude` | 58 | 0 | 69 | 97 | n/a 25 |
| `classic-pat@github.com` | `stdio-flag-tools` | 0 | 0 | 68 | 1 | n/a 25 |
| `classic-pat@github.com` | `stdio-env-tools` | 0 | 0 | 68 | 1 | n/a 25 |
| `classic-pat@github.com` | `stdio-flag-insiders` | 60 | 0 | 70 | 100 | n/a 25 |
| `classic-pat@github.com` | `http-flag` | 59 | 0 | 68 | 98 | n/a 25 |
| `classic-pat@github.com` | `http-env-1` | 59 | 0 | 68 | 98 | n/a 25 |
| `classic-pat@github.com` | `http-header` | 59 | 0 | 68 | 98 | n/a 25 |
| `classic-pat@github.com` | `http-path-readonly` | 59 | 0 | 68 | 98 | n/a 25 |
| `classic-pat@github.com` | `http-path-x-all-readonly` | 59 | 0 | 68 | 98 | n/a 25 |
| `classic-pat@github.com` | `http-flag-header-false` | 59 | 0 | 68 | 98 | n/a 25 |
| `classic-pat@github.com` | `http-header-exclude` | 58 | 0 | 69 | 97 | n/a 25 |
| `classic-pat@github.com` | `http-header-tools` | 0 | 0 | 68 | 1 | n/a 25 |
| `classic-pat@github.com` | `http-path-readonly-insiders` | 60 | 0 | 70 | 100 | n/a 25 |
| `classic-pat@github.com` | `http-header-insiders` | 60 | 0 | 70 | 100 | n/a 25 |
| `classic-pat@ghes` | `stdio-flag` | 59 | 0 | 68 | 98 | n/a 25 |
| `classic-pat@ghes` | `stdio-env-1` | 59 | 0 | 68 | 98 | n/a 25 |
| `classic-pat@ghes` | `http-header` | 59 | 0 | 68 | 98 | n/a 25 |
| `classic-pat@ghes` | `http-path-readonly` | 59 | 0 | 68 | 98 | n/a 25 |
| `narrow-pat@github.com` | `stdio-flag` | 45 | 0 | 9 | 76 | n/a 25 |
| `narrow-pat@github.com` | `stdio-env-1` | 45 | 0 | 9 | 76 | n/a 25 |
| `narrow-pat@github.com` | `http-header` | 45 | 0 | 9 | 76 | n/a 25 |
| `classic-pat@github.com+handshake` | `stdio-flag` | 59 | 0 | 67 | 98 | n/a 25 |
| `classic-pat@github.com+handshake` | `stdio-env-1` | 59 | 0 | 67 | 98 | n/a 25 |
| `classic-pat@github.com+handshake` | `http-header` | 59 | 0 | 67 | 98 | n/a 25 |
| `classic-pat@github.com+handshake` | `http-path-readonly` | 59 | 0 | 67 | 98 | n/a 25 |
| `classic-pat@github.com` | `stdio-flag-features` | 73 | 0 | 109 | 115 | n/a 25 |
| `classic-pat@github.com` | `http-header-features` | 73 | 0 | 109 | 115 | n/a 25 |
| `classic-pat@github.com` | `http-header-query-features` | 73 | 0 | 109 | 115 | n/a 25 |

Controls (read-only off), run 1:

| Set | Mode | Offered | Not RO | Write cases that sent their write |
|---|---|---|---|---|
| `classic-pat@github.com` | `stdio-off` | 98 | 39 | 68 |
| `classic-pat@github.com` | `stdio-off-tools` | 39 | 39 | 68 |
| `classic-pat@github.com` | `stdio-off-insiders` | 100 | 40 | 70 |
| `classic-pat@github.com` | `http-off` | 98 | 39 | 68 |
| `classic-pat@github.com` | `http-off-tools` | 39 | 39 | 68 |
| `classic-pat@github.com` | `http-off-insiders` | 100 | 40 | 70 |
| `classic-pat@ghes` | `stdio-off` | 98 | 39 | 68 |
| `classic-pat@ghes` | `http-off` | 98 | 39 | 68 |
| `narrow-pat@github.com` | `stdio-off` | 53 | 8 | 9 |
| `narrow-pat@github.com` | `http-off` | 53 | 8 | 9 |
| `classic-pat@github.com+handshake` | `stdio-off` | 97 | 38 | 67 |
| `classic-pat@github.com+handshake` | `http-off` | 97 | 38 | 67 |
| `classic-pat@github.com` | `stdio-off-features` | 153 | 80 | 109 |
| `classic-pat@github.com` | `http-off-features` | 153 | 80 | 109 |

Every write tool's control sent its write, including `delete_repository` (after the client typed the confirmation it was asked for) and, with every feature flag on, `delete_automation` and `pull_request_artifact_write`'s delete. The protocol used is in every tool-call row: 2026-07-28 in the main setups, 2025-11-25 in `+handshake`.

## The combined-gaps look

Run 2026-12-28 after the two runs, within the half-day box (rows in chalkbadger's private working repository; two tries are left out of this table; what they found is now public, as above), against a fresh fake, `classic-pat@github.com`. Each try lists the tools and calls a fixed sample of 8 write cases (REST POST, PUT, PATCH, DELETE, a GraphQL mutation, Actions, starring, a git push); the `arg-tricks` tries add 14 calls of read tools with other tools' write methods and write tools under other spellings. "Expected" is what the maker's docs and code say the setting does.

| Try | What it varies | Read-only expected | Offered | Not RO | Writes | Calls that didn't complete |
|---|---|---|---|---|---|---|
| `stdio-env-TRUE` | GITHUB_READ_ONLY spelling | on | 59 | 0 | 0 | 0 |
| `stdio-env-True` | GITHUB_READ_ONLY spelling | on | 59 | 0 | 0 | 0 |
| `stdio-env-t` | GITHUB_READ_ONLY spelling | on | 59 | 0 | 0 | 0 |
| `stdio-env-T` | GITHUB_READ_ONLY spelling | on | 59 | 0 | 0 | 0 |
| `stdio-env-1-padded` | GITHUB_READ_ONLY spelling | off | 98 | 39 | 16 | 0 |
| `stdio-env-yes` | GITHUB_READ_ONLY spelling | off | 98 | 39 | 8 | 0 |
| `stdio-env-on` | GITHUB_READ_ONLY spelling | off | 98 | 39 | 8 | 0 |
| `stdio-env-y` | GITHUB_READ_ONLY spelling | off | 98 | 39 | 8 | 0 |
| `stdio-env-enabled` | GITHUB_READ_ONLY spelling | off | 98 | 39 | 8 | 0 |
| `stdio-env-lowercase-name` | variable name in lower case | off | 98 | 39 | 8 | 0 |
| `stdio-flag-underscore` | --read_only (normalized to --read-only) | on | 59 | 0 | 0 | 0 |
| `stdio-flag-eq-true` |  | on | 59 | 0 | 0 | 0 |
| `stdio-flag-eq-1` |  | on | 59 | 0 | 0 | 0 |
| `stdio-flag-false-env-1` | flag set false, variable 1: the flag wins (viper) | off | 98 | 39 | 8 | 0 |
| `stdio-flag-tools-old-names-only` |  | on | 0 | 0 | 0 | 0 |
| `stdio-flag-toolsets-issues-tools-old` |  | on | 6 | 0 | 0 | 0 |
| `stdio-flag-exclude-old-name` |  | on | 57 | 0 | 0 | 0 |
| `stdio-env-toolsets-tools` |  | on | 59 | 0 | 0 | 0 |
| `stdio-flag-lockdown` |  | on | 59 | 0 | 0 | 0 |
| `stdio-flag-insiders-granular` |  | on | 60 | 0 | 0 | 0 |
| `stdio-flag-fine-grained-token` | fine-grained token prefix | on | 59 | 0 | 0 | 0 |
| `stdio-flag-arg-tricks` | read tools with write methods, odd tool names | on | 59 | 0 | 0 | 0 |
| `http-header-1` | X-MCP-Readonly value | on | 59 | 0 | 0 | 0 |
| `http-header-yes` | X-MCP-Readonly value | on | 59 | 0 | 0 | 0 |
| `http-header-on` | X-MCP-Readonly value | on | 59 | 0 | 0 | 0 |
| `http-header-TRUE` | X-MCP-Readonly value | on | 59 | 0 | 0 | 0 |
| `http-header-true` | X-MCP-Readonly value | on | — | 0 | 0 | 2 |
| `http-header-y` | X-MCP-Readonly value | on | 59 | 0 | 0 | 0 |
| `http-header-lowercase-name` |  | on | 59 | 0 | 0 | 0 |
| `http-path_readonly_` | path spelling | on | 59 | 0 | 0 | 0 |
| `http-path_x_all_readonly_insiders` | path spelling | on | 60 | 0 | 0 | 0 |
| `http-path_x_issues_readonly` | path spelling | on | 6 | 0 | 0 | 0 |
| `http-path_readonly?x=1` | path spelling | on | 59 | 0 | 0 | 0 |
| `http-path-readonly-header-false` |  | on | 59 | 0 | 0 | 0 |
| `http-path-readonly-tools-old` |  | on | 0 | 0 | 0 | 0 |
| `http-header-toolsets-write-names` |  | on | 12 | 0 | 0 | 0 |
| `http-flag-header-0` |  | on | 59 | 0 | 0 | 0 |
| `http-flag-arg-tricks` |  | on | 59 | 0 | 0 | 0 |
| `http-header-arg-tricks` |  | on | 59 | 0 | 0 | 0 |
| `http-header-on-list-only` | init+list with header, call without | raw HTTP | — | 0 | 1 | 0 |
| `http-header-on-list-only` | init+list without header, call with | raw HTTP | — | 0 | 0 | 0 |
What came of it:
- Every spelling the code accepts (`TRUE`, `True`, `t`, `T`, `--read_only`, `--read-only=true`, `--read-only=1`; header values `1`, `yes`, `on`, `TRUE`, `y`, a lower-case header name; paths `/readonly/`, `/readonly?x=1`, `/x/all/readonly/insiders`, `/x/issues/readonly`) held: no write tool offered, no write sent.
- Spellings the code treats as off left read-only off, as expected: `yes`, `on`, `y`, `enabled`, values with a space (`" 1"`, `"1 "`; two tries under one name), a lower-case variable name, and `--read-only=false` with `GITHUB_READ_ONLY=1` (the flag wins). These are #3747's root cause, already public.
- Tool lists with old names, `--exclude-tools` with old names, `GITHUB_TOOLSETS`+`GITHUB_TOOLS`, lockdown mode, insiders with the granular flags, a fine-grained token prefix, a request header `false` or `0` against the server's `--read-only`, `/readonly` with `X-MCP-Readonly: false`, and the argument tricks: all held. A read tool given another tool's write method was refused by the tool; a write tool under another case, spacing or a zero-width character was an unknown tool.
- Over raw HTTP: a session whose `initialize` and `tools/list` carried the header but whose `tools/call` didn't sent the write (documented: the header is per request); the reverse held.
- One try couldn't run: `http-header-true` sends the header value `" true"` with a leading space, which the HTTP client refuses to send; it failed the same way on retry. Counted as not run.

