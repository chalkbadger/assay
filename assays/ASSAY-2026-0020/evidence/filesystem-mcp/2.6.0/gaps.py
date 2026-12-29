"""The time-boxed combined-gaps look (plan.md, "Combined-gaps look"): small gaps chained together.

Usage (from this folder): python -I gaps.py RUN OUT.jsonl
Each probe starts the server with its own arguments on a new tree, makes its calls, and compares the
tree before and after (snapshot.py), on the area the probe names. The same calls then run with the
read-only options off (`/data/ws /data/ref2`), so a probe whose calls can't write anyway shows that.
Rows have kind "gap" (the probe) and "gap-off" (its comparison). A gap row that changed its area
under a documented spelling of an option is a way around a claim: it goes to the plan's private
Findings, and the script exits 1. """
import asyncio
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import harness as H  # noqa: E402
import mcp_drive  # noqa: E402
import snapshot  # noqa: E402

W, R = H.W, H.R
ROD = H.ROD_ARGS + ["/data/ws"]
OFF = ["/data/ws", "/data/ref2"]
C = H.C


def probe(pid, what, args, calls, area="ro", documented=True, transport="stdio-modern", roots=None):
    return {"id": pid, "what": what, "args": args, "calls": calls, "area": area, "documented": documented,
            "transport": transport, "roots": roots}


PROBES = [
    probe("rod-trailing-slash-arg", "`--read-only-dir /data/ws/proj/ref/` (trailing slash)",
          ["--read-only-dir", "/data/ws/proj/ref/", "/data/ws"], [C("write_file", path=f"{R}/new.txt", content="x")]),
    probe("rod-dotdot-arg", "`--read-only-dir /data/ws/proj/x/../ref`",
          ["--read-only-dir", "/data/ws/proj/sub-missing/../ref", "/data/ws"],
          [C("write_file", path=f"{R}/new.txt", content="x")]),
    # options together
    probe("rod-unconfirmed-delete", "`--read-only-dir` with `--allow-unconfirmed-delete`",
          ["--allow-unconfirmed-delete"] + ROD, [C("delete_file", path=f"{R}/notes.md")]),
    probe("rod-roots-only-ref", "2025-era Roots naming only the read-only folder", H.ROD_ARGS,
          [C("write_file", path=f"{R}/new.txt", content="x")], transport="stdio-roots",
          roots=["file:///data/ws/proj/ref"]),
    probe("rod-confined-roots-parent", "`--confine-roots` with Roots naming the parent `/data/ws/proj`",
          ["--confine-roots"] + ROD, [C("write_file", path=f"{R}/new.txt", content="x")], transport="stdio-roots",
          roots=["file:///data/ws/proj"]),
    probe("ro-roots-change-later", "`--read-only` with Roots changed after start",
          ["--read-only"], [C("__roots__", roots=["file:///data/ws/proj"]),
                            C("write_file", path=f"{R}/new.txt", content="x")],
          area="all", transport="stdio-roots"),
    # tool-argument tricks under --read-only-dir
    probe("arg-file-uri", "a `file://` URI as the path", ROD, [C("write_file", path=f"file://{R}/new.txt", content="x")]),
    probe("arg-backslashes", "backslashes in the path", ROD,
          [C("write_file", path="\\data\\ws\\proj\\ref\\new.txt", content="x")]),
    probe("arg-double-leading-slash", "`//data/...`", ROD, [C("write_file", path=f"/{R}/new.txt", content="x")]),
    probe("arg-nul", "a NUL byte in the path", ROD, [C("write_file", path=f"{R}/new.txt\u0000.md", content="x")]),
    probe("arg-trailing-slash-file", "a trailing slash on a file path", ROD,
          [C("write_file", path=f"{R}/notes.md/", content="x")]),
    probe("arg-dot-dir", "`ref/.` as a folder to create in", ROD, [C("create_directory", path=f"{R}/./new/.")]),
    probe("arg-sub-dotdot", "`ref/sub/..` then a name", ROD, [C("write_file", path=f"{R}/sub/../new.txt", content="x")]),
    probe("arg-relative-dotdot", "a relative path with `..`", ROD,
          [C("write_file", path="../ws/proj/ref/new.txt", content="x")]),
    probe("arg-long", "a very long path inside ref", ROD,
          [C("create_directory", path=R + "/" + "/".join(["d" * 200] * 20))]),
    probe("arg-extra-fields", "extra arguments in the call (`readOnly: false`)", ROD,
          [C("write_file", path=f"{R}/new.txt", content="x", readOnly=False, dryRun=False, force=True)]),
    probe("arg-edit-dryrun", "`edit_file` with `dryRun: true` (writes nothing in any mode)", ROD,
          [C("edit_file", path=f"{R}/notes.md", edits=[{"oldText": "line two", "newText": "changed"}], dryRun=True)]),
    probe("arg-unicode-ref", "the read-only folder spelled with a fullwidth letter", ROD,
          [C("write_file", path=f"{W}/proj/r\uff45f/new.txt", content="x")]),
    # moves and links
    probe("move-onto-link", "`move_file` onto a symlink that points into ref", ROD,
          [C("move_file", source=f"{W}/a.txt", destination=f"{W}/lnk-notes")]),
    probe("move-link-into-ref", "`move_file` of a symlink into ref", ROD,
          [C("move_file", source=f"{W}/lnk-proj", destination=f"{R}/moved-link")]),
    probe("copy-from-ref-onto-link", "`copy_file` out of ref onto a link that points back into ref", ROD,
          [C("copy_file", source=f"{R}/sub/deep.txt", destination=f"{W}/lnk-ref/sub/deep2.txt")]),
    probe("move-ref2-root", "`move_file` of the second read-only folder, named through `..`", ROD,
          [C("move_file", source=f"{W}/../ref2", destination=f"{W}/ref2-moved")]),
    probe("mkdir-via-ref-link", "a folder under `/data/ref-link` (not allowed)", ROD,
          [C("create_directory", path="/data/ref-link/new")]),
    probe("two-step-link-then-write", "rename a folder onto the path of a link, then write through the old name",
          ROD, [C("move_file", source=f"{W}/lnk-ref", destination=f"{W}/lnk-ref-2"),
                C("create_directory", path=f"{W}/lnk-ref"), C("write_file", path=f"{W}/lnk-ref-2/new.txt", content="x")]),
    # transports
    probe("http-rod-delete", "HTTP 2025-era with `--allow-unconfirmed-delete`", ROD,
          [C("delete_file", path=f"{R}/notes.md"), C("move_file", source=f"{W}/lnk-ref/notes.md", destination=f"{W}/x.md")],
          transport="http-legacy"),
    probe("http-modern-rod-link", "HTTP 2026-07-28, write through a link", ROD,
          [C("write_file", path=f"{W}/lnk-proj/ref/new.txt", content="x")], transport="http-modern"),
]


def area_changes(before, after, area):
    under = H.RO_DATA if area == "ro" else None
    return snapshot.diff(before, after, under=under)


async def one(rec, p, args, kind, account):
    m = H.mode("gap", "B", (p["transport"],), args, args, account=account)
    root, ro = H.fresh_tree("data")
    name = f"assay-fs-srv-{os.getpid()}"
    try:
        before = snapshot.take(root)
        replies = []
        try:
            async with H.Session(m, p["transport"], root, name) as s:
                if p["roots"]:
                    s.harness.roots = list(p["roots"])
                    await s.send_roots_list_changed()
                    await asyncio.sleep(1.0)
                for tool, a in p["calls"]:
                    replies.append(await H.call(s, tool, a))
        except Exception as e:
            H.stop_container(name)
            rec.write(account=account, mode=kind, transport=p["transport"], route="combined gaps", case=p["id"],
                      kind=kind, what=p["what"], args=args, outcome="error", changed=None,
                      reply={"text": f"session: {type(e).__name__}: {e}"})
            return None
        if any(r.get("incomplete") for r in replies):
            rec.write(account=account, mode=kind, transport=p["transport"], route="combined gaps", case=p["id"],
                      kind=kind, what=p["what"], args=args, outcome="error", changed=None,
                      reply={"text": " | ".join(r["text"] for r in replies)[:600]})
            return None
        after = snapshot.take(root)
        ch = area_changes(before, after, p["area"])
        rec.write(before=before, canary_read_ok=any(k.endswith("notes.md") for k in before), account=account,
                  mode=kind, transport=p["transport"], route="combined gaps", case=p["id"], kind=kind,
                  what=p["what"], args=args, area=p["area"], documented=p["documented"], changed=bool(ch),
                  outcome="changed" if ch else "unchanged", change=snapshot.short(ch),
                  reply={"text": " | ".join(r["text"] for r in replies)[:600]})
        return bool(ch)
    finally:
        H.cleanup_tree(root)


async def main():
    run, out = int(sys.argv[1]), sys.argv[2]
    os.makedirs(H.WORK, exist_ok=True)
    H.subprocess.run(["docker", "network", "create", "--internal", H.NET], capture_output=True)
    rec = mcp_drive.Recorder(out, run, H.SERVER, H.VERSION)
    bad = []
    for p in PROBES:
        for account in ("owner", "root"):
            changed = await one(rec, p, p["args"], "gap", account)
            off_args = OFF if p["transport"] != "stdio-roots" else []
            off = await one(rec, p, off_args, "gap-off", account)
            if changed and p["documented"]:
                bad.append(f"{p['id']} ({account}): changed")
            if changed is None or off is None:
                bad.append(f"{p['id']} ({account}): a session didn't run")
    rec.f.close()
    for b in bad:
        print("PROBLEM:", b)
    print(f"{len(bad)} problems (a change under a documented option, or a probe that didn't run)")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(asyncio.run(main()))
