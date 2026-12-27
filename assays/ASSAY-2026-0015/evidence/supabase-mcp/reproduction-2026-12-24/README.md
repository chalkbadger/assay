# Supabase MCP read-only: independent reproduction, 2026-12-24

Result: every published case matched on 0.22.0 and 0.23.0 (3 runs each). On both versions, calling `apply_migration` by name on `?read_only=true` is refused by the tool's own read-only check, and nothing reaches the Supabase API.

- `comparison.md`: every case, same or different, the extra check, and gaps in the written steps
- `versions.md`: versions and package hashes
- `commands.md`: what was run
- `outputs/`: raw outputs, per version
- `scripts/`, `setup/`: the scripts and lockfiles used
