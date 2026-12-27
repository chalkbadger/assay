# Supabase MCP 0.23.0: `--read-only` with `--http` (fix check)

Run 2026-12-24 on a Linux cloud computer, `@supabase/mcp-server-supabase@0.23.0` from npm (released 2026-12-23, includes supabase/mcp#772). Same client as before (`../list-tools.mjs`); no Supabase project, no write sent.

| Setup | Result |
|---|---|
| `--http --read-only` (the #718 route), runs 1–3 | Server refuses to start, exit 1: "--read-only is not supported with --http. Set read_only in the URL instead, e.g. /mcp?read_only=true." |
| `--http`, URL `?read_only=true`, runs 1–3 | 23 tools, no write tools |
| `--http`, plain URL (control: read-only not asked) | 37 tools, 10 write tools |
| stdio `--read-only` (control) | 23 tools, no write tools |
| stdio, no flag (control) | 37 tools, 10 write tools |

On 0.22.0 the same `--http --read-only` start offered all 37 tools with no warning (see ../RESULTS.md). The fix chose option 2 from #718: stop with an error instead of silently ignoring the flag.
