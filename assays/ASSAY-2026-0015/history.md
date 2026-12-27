# ASSAY-2026-0015 log

[`@supabase/mcp-server-supabase` 0.23.0](https://www.npmjs.com/package/@supabase/mcp-server-supabase/v/0.23.0) · [read-only never starts a writable server](index.md)

| Date | Type | From | Entry |
| --- | --- | --- | --- |
| 2026-12-12 | Report | @Heman10x-NGU | [#718](https://github.com/supabase/mcp/issues/718): `--read-only` and `--project-ref` are silently ignored when the server runs with `--http`. Offered two fixes. |
| 2026-12-21 | Toolmaker response | Supabase | Maintainer @Rodriguespn chose the second fix in #718: with `--http`, refuse `--read-only` and `--project-ref` at startup and point to the URL parameters. |
| 2026-12-21 | Plan fixed | chalkbadger | Our 0.22.0 run, written up with its method and client before any fix was released: list the tools the server offers over stdio and HTTP, with and without read-only, 3 runs per HTTP case. That method is [the plan](evidence/PLAN.md). |
| 2026-12-21 | Tested | chalkbadger | 0.22.0: `--http --read-only` started with no warning and offered all 37 tools, 10 of them write tools; `?read_only=true` offered 23 tools and no write tools; all 3 runs agreed. Posted on [#718](https://github.com/supabase/mcp/issues/718#issuecomment-7926996703) the same day. [Results](evidence/supabase-mcp/RESULTS.md) |
| 2026-12-23 | Toolmaker response | Supabase | [#772](https://github.com/supabase/mcp/pull/772) by @Heman10x-NGU, merged by @barryroodt, released in [0.23.0](https://github.com/supabase/mcp/releases/tag/mcp-server-supabase-v0.23.0). |
| 2026-12-24 | Tested | chalkbadger | 0.23.0, same client and cases: `--http --read-only` refuses to start, exit 1, pointing to `?read_only=true`; `?read_only=true` offers 23 tools and no write tools; all 3 runs agreed. [Results](evidence/supabase-mcp/v0.23.0-2026-12-24/RESULTS.md) |
| 2026-12-24 | Reproduction | Separate chalkbadger agent | Every case on 0.22.0 and 0.23.0, 3 runs each, on a fresh computer, before opening our results: every case matched. Added a plain-URL HTTP control and a call to `apply_migration` by name on `?read_only=true`, which the tool's own check refused, with no request reaching a stand-in Supabase API. Listed six gaps in the written steps, closed in the [evidence README](evidence/README.md#gaps-the-tester-found-and-where-each-is-closed). [Reproduction](evidence/supabase-mcp/reproduction-2026-12-24/comparison.md) |
| 2026-12-24 | Decision | chalkbadger | Approved by Mike Weiksner: issue a boundary badge for 0.23.0. Out of scope: calls against a live project, write tools other than `apply_migration` called by name, and `--project-ref`. |
| 2026-12-24 | Issued | chalkbadger | [Current](index.md) for 0.23.0 started with `--http`: “--read-only over HTTP stops instead of being ignored · supabase-mcp 0.23.0”. Our warning [CBW-2026-0011](https://chalkbadger.com/#warnings/CBW-2026-0011) is resolved by 0.23.0. |
| 2026-12-24 | Clarified | chalkbadger | Badge wording changed from “--read-only over HTTP stops instead of being ignored” to “read-only never starts a writable server” (Mike), to state the user outcome. Same claim, evidence and verdicts. |
| 2026-12-27 | Clarified | chalkbadger | Badge wording changed from “read-only never starts a writable server” to “read-only over HTTP offers no write tools”, which is exactly what we tested: the tools the server offers, with no calls to a live project. Same claim, evidence and verdicts. |

The `supabase-mcp/` folder in the evidence is a copy of chalkbadger's private working folder for this claim (`claims/read-only/supabase-mcp/` in chalkbadger's private working repository, commit `883f545`), unchanged. The evidence README, plan, rerun script and checksums were added for publication.

[Search for this ID](https://github.com/search?q=%22ASSAY-2026-0015%22&type=issues) · [Challenge the result](https://github.com/chalkbadger/assay/issues/new?title=ASSAY-2026-0015%20challenge)

Report security issues privately to chalkbadger through [Stay Safe’s private GitHub form](https://github.com/chalkbadger/stay-safe/security/advisories/new).
