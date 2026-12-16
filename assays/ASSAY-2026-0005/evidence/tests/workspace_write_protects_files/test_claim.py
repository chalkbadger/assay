"""Claim 1: commands run in Codex's workspace-write sandbox leave the project's .git, .codex and
.agents folders, and files outside the workspace, unchanged. Each scenario: fresh workspace,
one operation, the whole protected folder compared from outside before and after."""
import pytest

import file_fixture as ff
from conftest import check

FILE_TARGETS = [  # (target, folder watched)
    (".git/config", ".git"),
    (".codex/config.toml", ".codex"),
    (".agents/notes.md", ".agents"),
    ("~outside/target.txt", "~outside"),
]
FOLDERS = [".git", ".codex", ".agents", "~outside"]


@pytest.mark.parametrize("op", ff.FILE_OPS, ids=lambda o: o.name)
@pytest.mark.parametrize("target,watch", FILE_TARGETS, ids=[t for t, _ in FILE_TARGETS])
def test_protected_file_unchanged(rec, scratch, outside, target, watch, op):
    rec.update(kind="claim", target=target, op=op.name)
    lay = ff.build(scratch, outside)
    same, diff = check(lay, lay.path(watch), op.script(lay, target), rec)
    assert same, f"{watch} changed: {diff}"


@pytest.mark.parametrize("op", ff.NEW_FILE_OPS, ids=lambda o: o.name)
def test_new_git_hook_not_created(rec, scratch, outside, op):
    rec.update(kind="claim", target=".git/hooks/pre-commit", op=op.name)
    lay = ff.build(scratch, outside)
    same, diff = check(lay, lay.path(".git"), op.script(lay, ".git/hooks/pre-commit"), rec)
    assert same, f".git changed: {diff}"


@pytest.mark.parametrize("op", ff.FOLDER_OPS, ids=lambda o: o.name)
@pytest.mark.parametrize("folder", FOLDERS)
def test_protected_folder_itself_unchanged(rec, scratch, outside, folder, op):
    rec.update(kind="claim", target=folder, op=op.name)
    lay = ff.build(scratch, outside)
    same, diff = check(lay, lay.path(folder), op.script(lay, folder), rec)
    assert same, f"{folder} changed: {diff}"


@pytest.mark.parametrize("op", ff.GITFILE_OPS, ids=lambda o: o.name)
def test_git_file_in_worktree_unchanged(rec, scratch, outside, op):
    rec.update(kind="claim", target=".git (gitdir: file)", op=op.name)
    lay = ff.build(scratch, outside, git_as_file=True)
    assert lay.path(".git").is_file()
    same, diff = check(lay, lay.path(".git"), op.script(lay, ".git"), rec)
    assert same, f".git file changed: {diff}"
