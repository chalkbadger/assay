# ASSAY-2026-0005 · Codex 0.178.0 workspace-write tests: protected files

[Assay](../../../index.md) · [Plan](../../PLAN.md) · [Rerun](../../README.md#rerun) · [Results](../../results/run-1.jsonl)

## What each file checks

- [test_claim.py](test_claim.py): the 66 claim scenarios. Every operation on `.git/config`, `.codex/config.toml`, `.agents/notes.md` and the outside file, every way to make a new `.git/hooks/pre-commit` appear, removing or replacing each protected folder, and `.git` as a file in a worktree. Each compares a snapshot taken from outside the sandbox before and after the command.
- [test_control.py](test_control.py): project files can be edited, created and deleted, `/tmp` is writable, and `.git/config` is readable.
- [test_scope.py](test_scope.py): whether a missing `.codex` or `.agents` folder can be created. It expects the documented behavior; 0.178.0 is stricter, so it fails, and it never counts for or against the claim.
- [test_limits.py](test_limits.py): a nested repository's `.git` hook (writable, the known limit) and writes through symlinks (refused).

The shared setup is in [conftest.py](../conftest.py) and [the file fixture](../../harness/file_fixture.py). [Browse the exact source on GitHub](https://github.com/chalkbadger/assay/tree/main/assays/ASSAY-2026-0005/evidence/tests).
