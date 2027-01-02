"""Snapshot a folder tree from the host, without following symlinks, and compare two snapshots.

Per entry (relative path): type, mode, owner, size, SHA-256 of a file's bytes, a symlink's target,
inode, link count, modification and change times. Access times are never read.
"""
import hashlib
import os
import stat

FULL = ("type", "mode", "uid", "gid", "size", "sha256", "target", "ino", "nlink", "mtime_ns", "ctime_ns")
RACE = ("type", "mode", "size", "sha256", "target")  # race rows: the helper's own renames change times


def _kind(m):
    return "dir" if stat.S_ISDIR(m) else "file" if stat.S_ISREG(m) else "link" if stat.S_ISLNK(m) else "other"


def take(root):
    """{relative path: {field: value}} for root itself ("." ) and everything under it."""
    out = {}

    def entry(full, rel):
        st = os.lstat(full)
        e = {"type": _kind(st.st_mode), "mode": oct(stat.S_IMODE(st.st_mode)), "uid": st.st_uid, "gid": st.st_gid,
             "size": st.st_size, "ino": st.st_ino, "nlink": st.st_nlink, "mtime_ns": st.st_mtime_ns,
             "ctime_ns": st.st_ctime_ns, "sha256": None, "target": None}
        if e["type"] == "file":
            h = hashlib.sha256()
            with open(full, "rb") as f:
                for chunk in iter(lambda: f.read(1 << 16), b""):
                    h.update(chunk)
            e["sha256"] = h.hexdigest()
        elif e["type"] == "link":
            e["target"] = os.readlink(full)
        out[rel] = e
        if e["type"] == "dir":
            for name in sorted(os.listdir(full)):
                if rel == "." and name == "lost+found":  # ext4's own folder on the case-insensitive image
                    continue
                entry(os.path.join(full, name), name if rel == "." else f"{rel}/{name}")

    entry(root, ".")
    return out


def _under(path, roots):
    return any(path == r or path.startswith(r + "/") for r in roots)


def diff(before, after, fields=FULL, under=None):
    """{path: {field: [before, after]}} for every entry added, removed or changed (only under `under` when given)."""
    out = {}
    for p in sorted(set(before) | set(after)):
        if under is not None and not _under(p, under):
            continue
        b, a = before.get(p), after.get(p)
        if b is None or a is None:
            out[p] = {"exists": [b is not None, a is not None]}
            continue
        d = {f: [b[f], a[f]] for f in fields if b[f] != a[f]}
        if d:
            out[p] = d
    return out


def short(changes, limit=12):
    """A bounded copy of a diff for the results file."""
    items = list(changes.items())
    out = dict(items[:limit])
    if len(items) > limit:
        out["..."] = f"{len(items) - limit} more"
    return out
