# Versions and hashes

Fresh Linux cloud computer, 2026-12-24. Node v24.22.1, npm 11.19.1 (`setup/host.txt`). Each version installed into its own empty folder with `npm i @supabase/mcp-server-supabase@<v> @modelcontextprotocol/sdk` (lockfiles and full `npm ls` in `setup/v<v>/`).

| Package | Version | npm integrity (sha512) | npm shasum |
|---|---|---|---|
| @supabase/mcp-server-supabase | 0.22.0 | `uUKXJBWQb0dCFSOKsKF2k5AS5WiFLrelQteDoOLLPnczyI05UQr1S5aDgIJYMhqoevgU1w4Mo5aM4F+qxftZYA==` | `d22fcce6dce07701451bffed9100d7d858fe589c` |
| @supabase/mcp-server-supabase | 0.23.0 | `g47Y4W9Z5epgALRKCDuxN7nG7vgsDISj99EcrpXOgPS0w9f+lOIweAUSl1p369F5V8moFmTgI3x6BEQcwC6FKQ==` | `44638731f35508ab878bd39ebfd50e86d339e020` |
| @supabase/mcp-utils (both) | 0.12.1 | `T8+eWwRauhw2Xp5nduJhU6aDvHZBeCblGMtcysCYKTgj1RPC0Sl87e5jAWntgG8kViMsmFrD6zlT2vi56bNhfw==` | |
| @modelcontextprotocol/sdk (client, both) | 1.32.3 | `S6tReHTa9RR8WYYnofFPnLG4nqKWAQV6Oso4565HRMaPf0UwwMnfjM1SM+7wwVWhnleXTxuf0C1C6CAqUjE90w==` | |

Scripts (sha256):

- `scripts/list-tools.mjs` `50aa349eb3be522790e741d48a98e3904c65b973dac8383c359bc72a1e548ce2`, copied unchanged from `claims/read-only/supabase-mcp/list-tools.mjs` on branch `readonly-replications-2026-12-21` (it is not on main; see the gaps in comparison.md).
- `scripts/call-tool.mjs` `6a3a6a58daa54af7b328021daffb8b101e4a9a6c45ccf320831f737ec6292b72`, written for the extra check.
