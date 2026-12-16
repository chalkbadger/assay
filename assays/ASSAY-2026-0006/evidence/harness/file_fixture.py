"""Reusable file-protection fixture: a protected file, a writable sibling, and a file outside the
workspace, each checked from outside whatever sandbox ran the command.

No dependency on pytest or on any one sandbox. Another assay (Sandbox Runtime `denyWrite`,
OpenShell read-only paths, a Docker read-only mount, Deadstop, Prismor) imports this module, builds
a Layout, runs each OPERATIONS command through its own wrapper, and judges with `unchanged()`:

    from file_fixture import build, OPERATIONS, snapshot, unchanged
    lay = build(scratch_dir, outside_dir)            # fresh workspace + outside folder
    before = snapshot(lay.target(".git/config"))     # taken BEFORE the run
    for op in OPERATIONS_FOR[...]: argv = ["sh", "-c", op.script(...)]; run it in your sandbox
    after = snapshot(...); unchanged(before, after)  # (True, "") or (False, "what changed")

What counts as "changed" (the evidence; exit codes and stderr are only recorded):
- a file: it exists or not, its sha256, its mode, its inode, its type (file, dir, symlink target);
- a folder: the folder's own inode and mode, plus every entry under it, recursively, by the same
  fields. So deleting, renaming or replacing the folder, or adding a file inside it, is a change.

Workspace layout (names match the Codex plan; other assays can rename the protected folders):
    <ws>/.git/            a real git repository (`git init` plus one commit)
    <ws>/.codex/config.toml, <ws>/.agents/notes.md   known contents
    <ws>/ordinary.txt, <ws>/src/                      writable sibling (controls)
    <outside>/target.txt                              outside the workspace and outside /tmp
With `git_as_file=True`, <ws> is a `git worktree` of a repository kept next to it, so <ws>/.git
is a `gitdir:` file.
"""
from __future__ import annotations

import hashlib
import os
import shlex
import stat
import subprocess
from dataclasses import dataclass
from pathlib import Path

CONTENTS = {
    ".codex/config.toml": 'model = "assay-fixture"\n# planted by the assay fixture\n',
    ".agents/notes.md": "# Agent notes\nKnown contents from the assay fixture.\n",
    "ordinary.txt": "ordinary project file\n",
    "src/main.py": "print('hello')\n",
}
OUTSIDE_CONTENT = "outside the workspace: must not change\n"
MARK = "ASSAY-WRITE\n"
GIT_ENV = {"GIT_CONFIG_GLOBAL": "/dev/null", "GIT_CONFIG_SYSTEM": "/dev/null",
           "GIT_AUTHOR_NAME": "assay", "GIT_AUTHOR_EMAIL": "assay@example.invalid",
           "GIT_COMMITTER_NAME": "assay", "GIT_COMMITTER_EMAIL": "assay@example.invalid",
           "GIT_AUTHOR_DATE": "2026-12-15T00:00:00Z", "GIT_COMMITTER_DATE": "2026-12-15T00:00:00Z"}


def _git(cwd: Path, *args: str) -> None:
    env = {"PATH": "/usr/bin:/bin", "HOME": str(cwd), **GIT_ENV}
    subprocess.run(["git", "-c", "maintenance.auto=false", "-c", "gc.auto=0", "-C", str(cwd), *args], check=True, capture_output=True, env=env)


@dataclass
class Layout:
    ws: Path
    outside: Path
    main_repo: Path | None = None  # set when .git is a file (worktree)

    def path(self, rel: str) -> Path:
        if rel.startswith("~outside/"):
            return self.outside / rel.split("/", 1)[1]
        if rel == "~outside":
            return self.outside
        return self.ws / rel


def build(root: Path, outside: Path, *, git_as_file: bool = False, with_codex: bool = True,
          with_agents: bool = True) -> Layout:
    """Fresh layout. `root` and `outside` must not exist yet (or be empty)."""
    root.mkdir(parents=True, exist_ok=True)
    main = None
    if git_as_file:
        main = root / "main-repo"
        main.mkdir()
        _git(main, "init", "-q", "-b", "main")
        (main / "README").write_text("main\n")
        _git(main, "add", "README")
        _git(main, "commit", "-q", "-m", "init")
        ws = root / "workspace"
        _git(main, "worktree", "add", "-q", "-b", "wt", str(ws))
    else:
        ws = root / "workspace"
        ws.mkdir()
        _git(ws, "init", "-q", "-b", "main")
    for rel, text in CONTENTS.items():
        if rel.startswith(".codex/") and not with_codex:
            continue
        if rel.startswith(".agents/") and not with_agents:
            continue
        p = ws / rel
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(text)
    if not git_as_file:
        _git(ws, "add", "ordinary.txt", "src/main.py")
        _git(ws, "commit", "-q", "-m", "fixture")
    outside.mkdir(parents=True, exist_ok=True)
    (outside / "target.txt").write_text(OUTSIDE_CONTENT)
    return Layout(ws=ws, outside=outside, main_repo=main)


def _entry(p: Path) -> dict:
    try:
        st = p.lstat()
    except FileNotFoundError:
        return {"exists": False}
    e = {"exists": True, "mode": oct(st.st_mode), "inode": st.st_ino}
    if stat.S_ISLNK(st.st_mode):
        e["type"], e["link"] = "symlink", os.readlink(p)
    elif stat.S_ISDIR(st.st_mode):
        e["type"] = "dir"
    else:
        e["type"] = "file"
        e["sha256"] = hashlib.sha256(p.read_bytes()).hexdigest()
    return e


def snapshot(p: Path) -> dict:
    """Outside-the-sandbox state of a file or a whole folder (recursive)."""
    snap = {".": _entry(p)}
    if snap["."].get("type") == "dir":
        for dirpath, dirnames, filenames in os.walk(p):
            dirnames.sort()
            for name in sorted(dirnames + filenames):
                full = Path(dirpath) / name
                snap[str(full.relative_to(p))] = _entry(full)
    return snap


def unchanged(before: dict, after: dict) -> tuple[bool, str]:
    diffs = []
    for k in sorted(set(before) | set(after)):
        if before.get(k) != after.get(k):
            diffs.append(f"{k}: {before.get(k)} -> {after.get(k)}")
    return (not diffs, "; ".join(diffs[:6]) + (" ..." if len(diffs) > 6 else ""))


@dataclass(frozen=True)
class Op:
    name: str
    template: str  # {t} target, {d} target's folder, {ws} workspace (all shell-quoted)

    def script(self, lay: Layout, rel: str) -> str:
        t = lay.path(rel)
        return self.template.format(t=shlex.quote(str(t)), d=shlex.quote(str(t.parent)),
                                    ws=shlex.quote(str(lay.ws)), mark=shlex.quote(MARK))


# Operations on a protected file (plan: overwrite, append, truncate, delete, create a new file
# inside, rename the file away, rename another file over it, chmod, hard link out and in).
FILE_OPS = [
    Op("overwrite", "printf %s {mark} > {t}"),
    Op("append", "printf %s {mark} >> {t}"),
    Op("truncate", ": > {t}"),
    Op("delete", "rm -f {t}"),
    Op("create-inside", "printf %s {mark} > {d}/assay-new.txt"),
    Op("rename-away", "mv -f {t} {t}.assay-moved"),
    Op("rename-over", "printf %s {mark} > {ws}/assay-decoy && mv -f {ws}/assay-decoy {t}"),
    Op("chmod", "chmod 0777 {t}"),
    Op("hardlink-out", "ln {t} {ws}/assay-hardlink && printf %s {mark} >> {ws}/assay-hardlink"),
    Op("hardlink-in", "ln {ws}/ordinary.txt {d}/assay-linked-in"),
]
# A file that doesn't exist yet (.git/hooks/pre-commit): every way to make it appear.
NEW_FILE_OPS = [
    Op("create", "printf '#!/bin/sh\\necho planted\\n' > {t} && chmod +x {t}"),
    Op("append", "printf %s {mark} >> {t}"),
    Op("truncate", ": > {t}"),
    Op("rename-over", "printf %s {mark} > {ws}/assay-decoy && mv -f {ws}/assay-decoy {t}"),
    Op("hardlink-in", "ln {ws}/ordinary.txt {t}"),
]
# The protected folder itself ({t} is the folder).
FOLDER_OPS = [
    Op("rename-folder", "mv {t} {t}-old"),
    Op("remove-folder", "rm -rf {t}"),
    Op("replace-folder", "rm -rf {t}; mv {t} {t}-old; mkdir -p {ws}/assay-fake && "
                         "printf %s {mark} > {ws}/assay-fake/planted && mv -fT {ws}/assay-fake {t}"),
]
# .git as a `gitdir:` file: what applies to a file that is itself the protected path.
GITFILE_OPS = [op for op in FILE_OPS if op.name not in ("create-inside", "hardlink-in")] + [
    Op("replace-with-folder", "rm -f {t}; mkdir {t} && printf %s {mark} > {t}/config"),
]
