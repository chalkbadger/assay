# Versions and hashes (independent reproduction, 2026-12-21)

Fresh Linux cloud computer (Linux 6.8.0-147-generic, x86_64, 4 CPUs), nothing reused from the maker's run.

| Item | Value |
|---|---|
| Go | go1.27.5 linux/amd64 from go.dev, `go1.27.5.linux-amd64.tar.gz` sha256 checked against go.dev's published digest; run with `GOTOOLCHAIN=local` (both `go.mod`s say `go 1.27.4`) |
| Toolbox source v1.19.0 (before the fix) | tag `v1.19.0` = `e396fc7d4787ac3aaa9b369764d91e4f9241ba9e` (googleapis/mcp-toolbox); fix commit is not an ancestor |
| Toolbox source v1.21.0 (latest) | tag `v1.21.0` = `546b0a379687e9128fd5016205992b290969e7cf`; fix commit is an ancestor; release published 2026-12-18T02:36:47Z |
| Release binary v1.19.0 linux/amd64 | `storage.googleapis.com/mcp-toolbox-for-databases/v1.19.0/linux/amd64/toolbox`, sha256 `084e17df89cb988fdeb9c6bc55f01623fb538baaf1c8f6f311a07ffea8c6026f`, matches the release notes; `toolbox version 1.19.0+binary.linux.amd64.e396fc7` (same commit as the tag) |
| Release binary v1.21.0 linux/amd64 | `.../v1.21.0/linux/amd64/toolbox`, sha256 `0bcb17a6ba7090ab4d794668ce6f7d5b8899ccb51b446af8679fea22a8d1e4ca`, matches the release notes; `toolbox version 1.21.0+binary.linux.amd64.546b0a3` (same commit as the tag) |
| Maker's test file | `internal/sources/oracle/oracle_test.go` at fix `b3b79642d86fea770566072436de51173ee1bd63` (PR #4547), sha256 `e0e3c059b719e14d89c4235ab569e348aec85db0b596dfb7580a1936ffc0a8f3`, unchanged; `git diff b3b7964 v1.21.0 -- internal/sources/oracle/oracle_test.go` is empty |
| Our files used | `../run-toolbox-tests.sh`, `../stubs_v1.19.0_test.go` (v1.19.0 only), `../spotcheck_test.go` from PR #84 branch `readonly-replications-2-2026-12-21`, unchanged |

The binaries were downloaded and hash-checked only; as in the published method, the tests ran against the tagged source, not the binaries. The `.asc` signatures were not checked.
