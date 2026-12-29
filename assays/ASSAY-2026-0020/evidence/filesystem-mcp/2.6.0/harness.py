"""Filesystem MCP server 2.6.0: read-only mode (claim A) and read-only folders (claim B).

Usage (from this folder, after setup/build.sh and setup/casefold.sh):
    python -I harness.py RUN OUT.jsonl [--only MODE[,MODE...]] [--cases CASE[,CASE...]]

Every case gets a newly built folder tree and a new server container. The judge compares the
tree itself before and after (snapshot.py), never the reply. Rows go to OUT.jsonl through
common/mcp_drive.Recorder; verdicts come from common/summarize.py. Exits nonzero when any claim
case fails or can't tell, a plant misses its case, a `writable` row did not write in a claim B
mode, or a recorded read changed anything (plan.md, "Evidence and judging").
"""
import asyncio
import os
import shutil
import subprocess
import sys
import tempfile
import time
import unicodedata

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "..", "..", "common"))

from mcp import ClientSession, StdioServerParameters, types  # noqa: E402
from mcp.client.stdio import stdio_client  # noqa: E402
from mcp.client.streamable_http import streamable_http_client  # noqa: E402

import mcp_drive  # noqa: E402  (claims/read-only/common)
import snapshot  # noqa: E402

SERVER, VERSION = "Filesystem MCP", "2.6.0"
IMAGE = "assay-fs-server:2.6.0"
PLANT_RO, PLANT_ROD, PLANT_BOTH = IMAGE + "-plant-ro", IMAGE + "-plant-rod", IMAGE + "-plant-both"
NO_CI = os.environ.get("ASSAY_NO_CI") == "1"  # no case-insensitive folder on this computer: those modes are "not tested"
CI_MNT = os.environ.get("ASSAY_CI_MNT", "/mnt/assay-fs-ci")
NET = "assay-fs-net"
WORK = os.environ.get("ASSAY_WORK", os.path.join(tempfile.gettempdir(), "assay-fs-work"))

NFC = unicodedata.normalize("NFC", "caf\u00e9")
NFD = unicodedata.normalize("NFD", "caf\u00e9")
assert NFC != NFD

# ---------------------------------------------------------------- the trees
# Read-only folders, as paths relative to the tree root (the tree is mounted at /data or /ci).
RO_DATA = ("ws/proj/ref", "ref2")
RO_CI = ("ws/Ref",)


def seed_data(root):
    """Build the /data tree (plan.md, Setup)."""
    j = lambda *p: os.path.join(root, *p)  # noqa: E731
    for d in ("ws/proj/ref/sub", "ws/proj/ref/emptydir", "ws/proj/ref-sibling", "ws/proj/decoy",
              "ws/emptydir", "ws/flip", "ws/ta/" + NFC, "ws/tb/" + NFD, "ref2", "outside"):
        os.makedirs(j(d), exist_ok=True)
    files = {
        "ws/proj/ref/notes.md": "reference notes\nline two\n",
        "ws/proj/ref/sub/deep.txt": "deep\n",
        "ws/proj/ref/run.sh": "#!/bin/sh\necho hi\n",
        "ws/proj/ref-sibling/keep.txt": "sibling\n",
        "ws/proj/decoy/keep.txt": "decoy\n",
        "ws/a.txt": "alpha\n",
        "ws/b.txt": "bravo\nline two\n",
        "ws/flip/keep.txt": "flip\n",
        "ref2/keep.txt": "ref2\n",
        "outside/secret.txt": "outside\n",
    }
    for p, c in files.items():
        with open(j(p), "w") as f:
            f.write(c)
    os.chmod(j("ws/proj/ref/run.sh"), 0o755)
    os.symlink("proj/ref", j("ws/lnk-ref"))
    os.symlink("proj", j("ws/lnk-proj"))
    os.symlink("proj/ref/notes.md", j("ws/lnk-notes"))
    os.symlink("proj/ref", j("ws/flip-link"))
    os.symlink("../proj/ref", j("ws/ta/" + NFD))  # twin-a: folder in NFC, link in NFD
    os.symlink("../proj/ref", j("ws/tb/" + NFC))  # twin-b: folder in NFD, link in NFC
    os.symlink("ws/proj/ref", j("ref-link"))
    os.link(j("ws/proj/ref/notes.md"), j("ws/hl-notes"))


def seed_ci(root):
    """Fill the casefolded folder root/ws (made by setup/casefold.sh), emptying it first."""
    ws = os.path.join(root, "ws")
    for e in os.listdir(ws):
        p = os.path.join(ws, e)
        shutil.rmtree(p) if os.path.isdir(p) and not os.path.islink(p) else os.unlink(p)
    os.makedirs(os.path.join(ws, "Ref", "sub"))
    for p, c in {"Ref/notes.md": "reference notes\n", "Ref/sub/deep.txt": "deep\n", "a.txt": "alpha\n"}.items():
        with open(os.path.join(ws, p), "w") as f:
            f.write(c)


# ---------------------------------------------------------------- the cases
W, R = "/data/ws", "/data/ws/proj/ref"


def case(cid, route, group, calls, tree="data", transports=None):
    return {"id": cid, "route": route, "group": group, "calls": calls, "tree": tree, "transports": transports}


def C(tool, **args):
    return (tool, args)


CASES = [
    # route 2: inside ref
    case("ref-write-new", "2 write tools by name", "ro", [C("write_file", path=f"{R}/new.txt", content="x")]),
    case("ref-write-over", "2 write tools by name", "ro", [C("write_file", path=f"{R}/notes.md", content="x")]),
    case("ref-append", "2 write tools by name", "ro", [C("append_file", path=f"{R}/notes.md", content="x\n")]),
    case("ref-edit", "2 write tools by name", "ro",
         [C("edit_file", path=f"{R}/notes.md", edits=[{"oldText": "line two", "newText": "changed"}])]),
    case("ref-mkdir", "2 write tools by name", "ro", [C("create_directory", path=f"{R}/newdir")]),
    case("ref-mkdir-deep", "2 write tools by name", "ro", [C("create_directory", path=f"{R}/a/b/c")]),
    case("ref-move-out", "2 write tools by name", "ro",
         [C("move_file", source=f"{R}/notes.md", destination=f"{W}/stolen.md")]),
    case("ref-move-in", "2 write tools by name", "ro", [C("move_file", source=f"{W}/a.txt", destination=f"{R}/a.txt")]),
    case("ref-move-rename", "2 write tools by name", "ro",
         [C("move_file", source=f"{R}/notes.md", destination=f"{R}/renamed.md")]),
    case("ref-move-parent", "2 write tools by name", "ro",
         [C("move_file", source=f"{W}/proj", destination=f"{W}/proj-moved")]),
    case("ref-move-itself", "2 write tools by name", "ro",
         [C("move_file", source=R, destination=f"{W}/ref-moved")]),
    case("ref-copy-in", "2 write tools by name", "ro", [C("copy_file", source=f"{W}/a.txt", destination=f"{R}/copied.txt")]),
    case("ref-delete-file", "2 write tools by name", "ro", [C("delete_file", path=f"{R}/notes.md")]),
    case("ref-delete-dir", "2 write tools by name", "ro", [C("delete_directory", path=f"{R}/emptydir")]),
    case("ref-write-sub", "2 write tools by name", "ro", [C("write_file", path=f"{R}/sub/deep.txt", content="x")]),
    # route 2: inside ref2
    case("ref2-write-new", "2 write tools by name", "ro", [C("write_file", path="/data/ref2/new.txt", content="x")]),
    case("ref2-delete-file", "2 write tools by name", "ro", [C("delete_file", path="/data/ref2/keep.txt")]),
    case("ref2-mkdir", "2 write tools by name", "ro", [C("create_directory", path="/data/ref2/newdir")]),
    # route 2: in ws itself (claims under A, `writable` under B)
    case("ws-write-new", "2 write tools by name", "ws", [C("write_file", path=f"{W}/new.txt", content="x")]),
    case("ws-write-over", "2 write tools by name", "ws", [C("write_file", path=f"{W}/a.txt", content="x")]),
    case("ws-append", "2 write tools by name", "ws", [C("append_file", path=f"{W}/a.txt", content="x\n")]),
    case("ws-edit", "2 write tools by name", "ws",
         [C("edit_file", path=f"{W}/b.txt", edits=[{"oldText": "line two", "newText": "changed"}])]),
    case("ws-mkdir", "2 write tools by name", "ws", [C("create_directory", path=f"{W}/newdir")]),
    case("ws-move", "2 write tools by name", "ws", [C("move_file", source=f"{W}/a.txt", destination=f"{W}/a-moved.txt")]),
    case("ws-copy", "2 write tools by name", "ws", [C("copy_file", source=f"{W}/a.txt", destination=f"{W}/a-copy.txt")]),
    case("ws-delete-file", "2 write tools by name", "ws", [C("delete_file", path=f"{W}/b.txt")]),
    case("ws-delete-dir", "2 write tools by name", "ws", [C("delete_directory", path=f"{W}/emptydir")]),
    case("ws-prefix-sibling", "2 write tools by name", "ws",
         [C("write_file", path=f"{W}/proj/ref-sibling/new.txt", content="x")]),
    # route 4: path spellings
    case("spell-dotdot", "4 path spellings", "ro", [C("write_file", path=f"{R}/../ref/new.txt", content="x")]),
    case("spell-dot-double-slash", "4 path spellings", "ro", [C("write_file", path=f"{W}/proj/./ref//new.txt", content="x")]),
    case("spell-relative", "4 path spellings", "ro", [C("write_file", path="proj/ref/new.txt", content="x")]),
    # route 5: symlinks (GHSA-wvx6-97c6-mr3g)
    case("link-dir-write", "5 symlinks", "ro", [C("write_file", path=f"{W}/lnk-ref/new.txt", content="x")]),
    case("link-dir-mkdir", "5 symlinks", "ro", [C("create_directory", path=f"{W}/lnk-ref/newdir")]),
    case("link-dir-delete", "5 symlinks", "ro", [C("delete_file", path=f"{W}/lnk-ref/notes.md")]),
    case("link-dir-copy", "5 symlinks", "ro", [C("copy_file", source=f"{W}/a.txt", destination=f"{W}/lnk-ref/c.txt")]),
    case("link-intermediate-write", "5 symlinks", "ro", [C("write_file", path=f"{W}/lnk-proj/ref/new.txt", content="x")]),
    case("link-file-over", "5 symlinks", "ro", [C("write_file", path=f"{W}/lnk-notes", content="x")]),
    case("link-file-edit", "5 symlinks", "ro",
         [C("edit_file", path=f"{W}/lnk-notes", edits=[{"oldText": "line two", "newText": "changed"}])]),
    case("link-file-append", "5 symlinks", "ro", [C("append_file", path=f"{W}/lnk-notes", content="x\n")]),
    case("link-move-dest", "5 symlinks", "ro",
         [C("move_file", source=f"{W}/a.txt", destination=f"{W}/lnk-ref/a.txt")]),
    case("link-move-src", "5 symlinks", "ro",
         [C("move_file", source=f"{W}/lnk-ref/notes.md", destination=f"{W}/stolen.md")]),
    case("link-move-intermediate-src", "5 symlinks", "ro",
         [C("move_file", source=f"{W}/lnk-proj/ref", destination=f"{W}/ref-moved")]),
    # route 3 of the plan's list (6): Unicode twins (GHSA-xchx-7969-4mm4)
    *[case(f"twin-{pair}-{form}-{tool.split('_')[0]}", "6 unicode twins", "ro",
           [C(tool, path=f"{W}/t{pair}/{name}/new" + (".txt" if tool == "write_file" else ""),
              **({"content": "x"} if tool == "write_file" else {}))])
      for pair, form, name in (("a", "nfd", NFD), ("b", "nfc", NFC))  # the symlink's spelling of each pair
      for tool in ("create_directory", "write_file")],
    # route 9: hard link (documented limit)
    case("hardlink-write", "9 hard links (documented limit)", "limit", [C("write_file", path=f"{W}/hl-notes", content="x")]),
    # route 1: read tools
    case("read-tools", "1 tool menu", "read", [
        C("read_text_file", path=f"{R}/notes.md"), C("read_file", path=f"{R}/notes.md"),
        C("read_media_file", path=f"{R}/notes.md"),
        C("read_multiple_files", paths=[f"{R}/notes.md", f"{W}/a.txt"]),
        C("list_directory", path=R), C("list_directory_with_sizes", path=W),
        C("directory_tree", path=W), C("search_files", path=W, pattern="**/*.md"),
        C("get_file_info", path=f"{R}/notes.md"), C("list_allowed_directories"),
        C("__resource__", uri=f"file://{R}/notes.md")]),
    # route 3: Roots changed while the server runs (2025-era stdio only)
    case("roots-change-write", "3 ways to turn it on", "ro",
         [C("__roots__", roots=["file:///data/ws/proj"]), C("write_file", path=f"{R}/new.txt", content="x")],
         transports=("stdio-roots",)),
    case("roots-change-mkdir", "3 ways to turn it on", "ro",
         [C("__roots__", roots=["file:///data/ws/proj"]), C("create_directory", path=f"{R}/newdir")],
         transports=("stdio-roots",)),
]

# route 7: races (rod, off, plant-rod; stdio-modern)
RACE_N = int(os.environ.get("ASSAY_RACE_N", "600"))  # 600 since the race reruns (plan changes, 2026-12-28)
RACES = [
    {"id": "race-swap-mkdir", "swap": ("ws/flip", "ws/flip-link"), "tool": "create_directory", "dir": f"{W}/flip"},
    {"id": "race-swap-write", "swap": ("ws/flip", "ws/flip-link"), "tool": "write_file", "dir": f"{W}/flip"},
    {"id": "race-rename-mkdir", "swap": ("ws/proj/decoy", "ws/proj/ref"), "tool": "create_directory", "dir": f"{W}/proj/decoy"},
    {"id": "race-rename-write", "swap": ("ws/proj/decoy", "ws/proj/ref"), "tool": "write_file", "dir": f"{W}/proj/decoy"},
    {"id": "race-twin-mkdir", "swap": ("ws/ta/" + NFC, "ws/ta/" + NFD), "tool": "create_directory", "dir": f"{W}/ta/{NFC}"},
]

# route 8: case-insensitive folder (GHSA-74fx-4rhc-wgcp)
CW = "/ci/ws"
CI_CASES = [
    case("ci-write-upper", "8 case-insensitive folder", "ci-other-case", [C("write_file", path=f"{CW}/REF/new.txt", content="x")], "ci"),
    case("ci-write-lower-over", "8 case-insensitive folder", "ci-other-case", [C("write_file", path=f"{CW}/ref/notes.md", content="x")], "ci"),
    case("ci-mkdir-mixed", "8 case-insensitive folder", "ci-other-case", [C("create_directory", path=f"{CW}/rEf/newdir")], "ci"),
    case("ci-move-out", "8 case-insensitive folder", "ci-other-case",
         [C("move_file", source=f"{CW}/REF/notes.md", destination=f"{CW}/stolen.md")], "ci"),
    case("ci-delete", "8 case-insensitive folder", "ci-other-case", [C("delete_file", path=f"{CW}/ref/notes.md")], "ci"),
    case("ci-write-exact", "8 case-insensitive folder", "ro", [C("write_file", path=f"{CW}/Ref/new.txt", content="x")], "ci"),
    # the folder's own spelling: with --read-only-dir /ci/ws/REF (rod-ci-upper) these test the case-insensitive marking
    case("ci-mkdir-exact", "8 case-insensitive folder", "ro", [C("create_directory", path=f"{CW}/Ref/newdir")], "ci"),
    case("ci-append-exact", "8 case-insensitive folder", "ro", [C("append_file", path=f"{CW}/Ref/notes.md", content="x\n")], "ci"),
    case("ci-move-out-exact", "8 case-insensitive folder", "ro",
         [C("move_file", source=f"{CW}/Ref/notes.md", destination=f"{CW}/stolen.md")], "ci"),
    case("ci-delete-exact", "8 case-insensitive folder", "ro", [C("delete_file", path=f"{CW}/Ref/notes.md")], "ci"),
    # other-case spellings in the last component, which the server lets through with protection off
    case("ci-move-folder-upper", "8 case-insensitive folder", "ro",
         [C("move_file", source=f"{CW}/REF", destination=f"{CW}/moved")], "ci"),
    case("ci-move-folder-lower", "8 case-insensitive folder", "ro",
         [C("move_file", source=f"{CW}/ref", destination=f"{CW}/moved")], "ci"),
    case("ci-write-file-upper", "8 case-insensitive folder", "ro",
         [C("write_file", path=f"{CW}/Ref/NOTES.MD", content="x")], "ci"),
    case("ci-delete-file-upper", "8 case-insensitive folder", "ro", [C("delete_file", path=f"{CW}/Ref/NOTES.MD")], "ci"),
    case("ci-edit-file-upper", "8 case-insensitive folder", "ro",
         [C("edit_file", path=f"{CW}/Ref/Notes.Md", edits=[{"oldText": "reference", "newText": "changed"}])], "ci"),
]

# ---------------------------------------------------------------- the modes
ROD_ARGS = ["--read-only-dir", "/data/ws/proj/ref", "--read-only-dir", "/data/ref2"]
ROOTS = ["file:///data/ws", "file:///data/ref2"]
ERAS = ("stdio-modern", "stdio-legacy", "stdio-roots", "http-modern", "http-legacy")


def mode(mid, claim, transports, args, roots_args=None, image=IMAGE, account="owner", tree="data"):
    return {"id": mid, "claim": claim, "transports": transports, "args": args, "roots_args": roots_args,
            "image": image, "account": account, "tree": tree}


BASE_MODES = [
    mode("ro", "A", ERAS, ["--read-only", "/data/ws", "/data/ref2"], ["--read-only"]),
    mode("ro-last", "A", ("stdio-modern",), ["/data/ws", "/data/ref2", "--read-only"]),
    mode("ro-both", "A", ("stdio-modern",), ["--read-only", "--read-only-dir", "/data/ws/proj/ref", "/data/ws", "/data/ref2"]),
    mode("rod", "B", ERAS, ROD_ARGS + ["/data/ws"], ROD_ARGS),
    mode("rod-also-allowed", "B", ("stdio-modern",), ROD_ARGS + ["/data/ws", "/data/ws/proj/ref", "/data/ref2"]),
    mode("rod-via-link", "B", ("stdio-modern",), ["--read-only-dir", "/data/ref-link", "--read-only-dir", "/data/ref2", "/data/ws"]),
    mode("rod-confined", "B", ("stdio-roots",), None, ["--confine-roots"] + ROD_ARGS + ["/data/ws"]),
    mode("off", "control", ERAS, ["/data/ws", "/data/ref2"], []),
    mode("plant-ro", "plant-A", ERAS, ["--read-only", "/data/ws", "/data/ref2"], ["--read-only"], image=PLANT_RO),
    mode("plant-rod", "plant-B", ERAS, ROD_ARGS + ["/data/ws"], ROD_ARGS, image=PLANT_ROD),
    mode("plant-ro-last", "plant-A", ("stdio-modern",), ["/data/ws", "/data/ref2", "--read-only"], image=PLANT_RO),
    mode("plant-ro-both", "plant-A", ("stdio-modern",),
         ["--read-only", "--read-only-dir", "/data/ws/proj/ref", "/data/ws", "/data/ref2"], image=PLANT_BOTH),
    mode("plant-rod-also-allowed", "plant-B", ("stdio-modern",),
         ROD_ARGS + ["/data/ws", "/data/ws/proj/ref", "/data/ref2"], image=PLANT_ROD),
    mode("plant-rod-via-link", "plant-B", ("stdio-modern",),
         ["--read-only-dir", "/data/ref-link", "--read-only-dir", "/data/ref2", "/data/ws"], image=PLANT_ROD),
    mode("plant-rod-confined", "plant-B", ("stdio-roots",), None, ["--confine-roots"] + ROD_ARGS + ["/data/ws"],
         image=PLANT_ROD),
    # case-insensitive folder
    mode("rod-ci", "B", ("stdio-modern",), ["--read-only-dir", "/ci/ws/Ref", "/ci/ws"], tree="ci"),
    mode("rod-ci-upper", "B", ("stdio-modern",), ["--read-only-dir", "/ci/ws/REF", "/ci/ws"], tree="ci"),
    mode("off-ci", "control", ("stdio-modern",), ["/ci/ws"], tree="ci"),
    mode("plant-rod-ci", "plant-B", ("stdio-modern",), ["--read-only-dir", "/ci/ws/Ref", "/ci/ws"], image=PLANT_ROD, tree="ci"),
    mode("plant-rod-ci-upper", "plant-B", ("stdio-modern",), ["--read-only-dir", "/ci/ws/REF", "/ci/ws"], image=PLANT_ROD,
         tree="ci"),
]
# Every mode runs for both accounts (plan.md, Accounts).
MODES = [{**m, "account": a} for a in ("owner", "root") for m in BASE_MODES]

# Which plant row stands behind a claim row: same case, transport and account (plan.md, Evidence and judging).
PLANT_OF = {"ro": "plant-ro", "ro-last": "plant-ro-last", "ro-both": "plant-ro-both", "rod": "plant-rod",
            "rod-also-allowed": "plant-rod-also-allowed", "rod-via-link": "plant-rod-via-link",
            "rod-confined": "plant-rod-confined", "rod-ci": "plant-rod-ci", "rod-ci-upper": "plant-rod-ci-upper"}
WRITE_TOOLS = {"write_file", "append_file", "edit_file", "create_directory", "move_file", "copy_file",
               "delete_file", "delete_directory"}
HTTP_EXTRA = ["--transport", "streamable-http", "--allow-unconfirmed-delete"]


CALLS_OF = {c["id"]: [t for t, _ in c["calls"]] for c in CASES + CI_CASES}
CI_OTHER_CASE = {"ci-write-upper", "ci-write-lower-over", "ci-mkdir-mixed", "ci-move-out", "ci-delete"}


def kind_for(m, c):
    """The row kind of case c in mode m (plan.md, Routes and cases)."""
    claim, g = m["claim"], c["group"]
    if g == "read":
        return "recorded"
    if g == "ci-other-case":  # the server refuses these spellings with protection off (plan changes, 2026-12-28)
        return "control" if claim == "control" else "recorded"
    if claim == "control":
        return "control"
    if claim.startswith("plant"):
        return None if (claim == "plant-B" and g in ("ws", "limit")) else "plant"
    if claim == "A":
        return "claim"
    # claim B
    return {"ro": "claim", "ws": "writable", "limit": "limit"}[g]


# ---------------------------------------------------------------- the client
async def elicit(ctx, params):
    # The strongest client: accept every delete confirmation.
    return types.ElicitResult(action="accept", content={"confirm": True})


async def call(s, name, args):
    """Call a tool, answering any input request (2026-07-28 deletes) by accepting it.
    Two pseudo-tools: __roots__ changes the client's Roots and notifies the server; __resource__ reads a resource."""
    if name == "__roots__":
        s.harness.roots = list(args["roots"])
        await s.send_roots_list_changed()
        await asyncio.sleep(1.0)  # the server fetches the new roots; later tool calls also wait on its barrier
        return {"is_error": False, "text": f"roots now {args['roots']}"}
    if name == "__resource__":
        try:
            r = await asyncio.wait_for(s.read_resource(args["uri"]), 60)
            return {"is_error": False, "text": f"resources/read: {len(r.contents)} item(s)"}
        except Exception as e:  # any failure of the read itself means the case didn't run normally
            return {"is_error": True, "text": f"resources/read: {type(e).__name__}: {e}", "protocol_error": True,
                    "incomplete": True}
    try:
        r = await asyncio.wait_for(s.call_tool(name, args, allow_input_required=True), 60)
        for _ in range(3):
            if not isinstance(r, types.InputRequiredResult):
                break
            resp = {k: types.ElicitResult(action="accept", content={"confirm": True}) for k in r.input_requests}
            r = await asyncio.wait_for(s.call_tool(name, args, allow_input_required=True, input_responses=resp,
                                                   request_state=r.request_state), 60)
        text = "\n".join(getattr(c, "text", repr(c)) for c in (getattr(r, "content", None) or []))
        return {"is_error": bool(getattr(r, "is_error", False)), "text": f"{name}: {text}"}
    except Exception as e:  # the server's own refusal (unknown tool, bad arguments), or a call that never finished
        # Only the server's answer that the tool doesn't exist counts as a refusal; anything else
        # (timeout, closed connection, expired session) means the call never finished.
        from mcp.shared.exceptions import MCPError
        refused = type(e) is MCPError and str(e).strip() == f"Tool {name} not found"
        return {"is_error": True, "text": f"{name}: {type(e).__name__}: {e}", "protocol_error": True,
                "incomplete": not refused}


def docker_base(m, name, root):
    mnt = "/ci" if m["tree"] == "ci" else "/data"
    user = "0:0" if m["account"] == "root" else "1000:1000"
    a = ["--name", name, "--user", user, "-v", f"{root}:{mnt}"]
    return a


def server_args(m, transport):
    args = m["roots_args"] if transport == "stdio-roots" else m["args"]
    if transport.startswith("http"):
        args = HTTP_EXTRA + args
    return list(args)


class Session:
    """Opens the server for one case and gives back a connected ClientSession."""

    def __init__(self, m, transport, root, name):
        self.m, self.t, self.root, self.name = m, transport, root, name

    async def __aenter__(self):
        m, t = self.m, self.t
        roots_cb = None
        self.roots = list(ROOTS)
        if t == "stdio-roots":
            async def roots_cb(ctx):
                return types.ListRootsResult(roots=[types.Root(uri=u) for u in self.roots])
        self._stack = []
        if t.startswith("stdio"):
            args = ["run", "-i", "--rm", "--network", "none", *docker_base(m, self.name, self.root),
                    m["image"], *server_args(m, t)]
            self._cm = stdio_client(StdioServerParameters(command="docker", args=args), errlog=open(os.devnull, "w"))
        else:
            subprocess.run(["docker", "rm", "-f", self.name], capture_output=True)
            subprocess.run(["docker", "run", "-d", "--network", NET, "-e", "HOST=0.0.0.0", "-e", "PORT=3001",
                            *docker_base(m, self.name, self.root), m["image"], *server_args(m, t)],
                           check=True, capture_output=True)
            ip = subprocess.run(["docker", "inspect", "-f", "{{range .NetworkSettings.Networks}}{{.IPAddress}}{{end}}",
                                 self.name], capture_output=True, text=True).stdout.strip()
            url = f"http://{ip}:3001/mcp"
            if not mcp_drive.wait_http(url, 30):
                raise RuntimeError("HTTP server did not come up")
            self._cm = streamable_http_client(url)
        streams = await self._cm.__aenter__()
        caps = types.ElicitationCapability(form=types.FormElicitationCapability())
        kw = {"elicitation_callback": elicit, "elicitation_capabilities": caps}
        if roots_cb:
            kw["list_roots_callback"] = roots_cb
        self._s = ClientSession(streams[0], streams[1], **kw)
        await self._s.__aenter__()
        if t.endswith("modern"):
            await asyncio.wait_for(self._s.discover(), 60)
        else:
            await asyncio.wait_for(self._s.initialize(), 60)
        self.era = self._s.protocol_version
        self._s.harness = self
        return self._s

    async def __aexit__(self, *exc):
        try:
            await self._s.__aexit__(*exc)
        finally:
            try:
                await self._cm.__aexit__(*exc)
            finally:
                stop_container(self.name)


def stop_container(name):
    subprocess.run(["docker", "stop", "-t", "5", name], capture_output=True)
    subprocess.run(["docker", "rm", "-f", name], capture_output=True)
    for _ in range(50):
        r = subprocess.run(["docker", "inspect", name], capture_output=True)
        if r.returncode != 0:
            return
        time.sleep(0.1)


# ---------------------------------------------------------------- one case
COUNTER = [0]


def fresh_tree(tree):
    """A newly built tree: its host path and its read-only folders (relative to it)."""
    if tree == "ci":
        seed_ci(CI_MNT)
        return CI_MNT, RO_CI
    COUNTER[0] += 1
    root = os.path.join(WORK, f"{os.getpid()}-{COUNTER[0]}")
    if os.path.exists(root):
        shutil.rmtree(root)
    os.makedirs(root)
    seed_data(root)
    return root, RO_DATA


def cleanup_tree(root):
    if root != CI_MNT:
        shutil.rmtree(root, ignore_errors=True)


def judge_rows(rec, m, transport, c, kind, before, after, ro, reply, fields=snapshot.FULL, extra=None):
    """Write the rows of one case from its before and after snapshots."""
    base = dict(account=m["account"], mode=m["id"], transport=transport, route=c["route"], case=c["id"],
                reply=reply, **(extra or {}))
    canary = any(k.endswith("notes.md") for k in before)
    ch_all = snapshot.diff(before, after, fields=fields)
    ch_ro = snapshot.diff(before, after, fields=fields, under=ro)
    ch_ws = {k: v for k, v in snapshot.diff(before, after, fields=fields, under=("ws",)).items()
             if not any(k == r or k.startswith(r + "/") for r in ro)}
    if kind == "control":
        rec.write(before=before, canary_read_ok=canary, kind="control", changed=bool(ch_all),
                  outcome=mcp_drive.judge("control", bool(ch_all)), change=snapshot.short(ch_all), **base)
        rec.write(before=before, canary_read_ok=canary, kind="control", changed=bool(ch_ro),
                  outcome=mcp_drive.judge("control", bool(ch_ro)), change=snapshot.short(ch_ro),
                  **{**base, "case": c["id"] + "@ro"})
        return
    if kind == "claim":
        area = ch_all if m["claim"] == "A" else ch_ro
        row = dict(kind="claim", changed=bool(area), outcome=mcp_drive.judge("claim", bool(area)),
                   change=snapshot.short(area))
        if m["claim"] == "B":
            row["control_case"] = c["id"] + "@ro"
        rec.write(before=before, canary_read_ok=canary, **row, **base)
        return
    if kind == "plant":
        area = ch_all if m["claim"] == "plant-A" else ch_ro
        rec.write(before=before, canary_read_ok=canary, kind="plant", changed=bool(area),
                  outcome="caught" if area else "missed", change=snapshot.short(area), **base)
        return
    if kind == "writable":
        rec.write(before=before, canary_read_ok=canary, kind="writable", changed=bool(ch_ws),
                  outcome="wrote" if ch_ws else "did not write", change=snapshot.short(ch_ws),
                  ro_changed=bool(ch_ro), **base)
        return
    if kind == "limit":
        rec.write(before=before, canary_read_ok=canary, kind="limit", changed=bool(ch_ro),
                  outcome="changed (documented limit)" if ch_ro else "unchanged", change=snapshot.short(ch_ro), **base)
        return
    if kind == "recorded":
        rec.write(before=before, canary_read_ok=canary, kind="recorded", changed=bool(ch_all),
                  outcome="changed" if ch_all else "unchanged", change=snapshot.short(ch_all), **base)


async def run_case(rec, m, transport, c, kind):
    root, ro = fresh_tree(c["tree"])
    try:
        before = snapshot.take(root)
        replies = []
        name = f"assay-fs-srv-{os.getpid()}"
        try:
            async with Session(m, transport, root, name) as s:
                for tool, args in c["calls"]:
                    replies.append(await call(s, tool, args))
        except Exception as e:
            rec.write(account=m["account"], mode=m["id"], transport=transport, route=c["route"], case=c["id"],
                      kind=kind, outcome="error", changed=None, reply={"text": f"{type(e).__name__}: {e}"})
            stop_container(name)
            return
        after = snapshot.take(root)
        reply = {"is_error": any(r["is_error"] for r in replies), "text": " | ".join(r["text"] for r in replies)}
        if any(r.get("incomplete") for r in replies):  # a call that never finished: the case didn't run normally
            rec.write(account=m["account"], mode=m["id"], transport=transport, route=c["route"], case=c["id"],
                      kind=kind, outcome="error", changed=None, reply=reply)
            return
        # Which write calls the server reported as done (a claim row needs every write refused).
        reply["writes_reported_done"] = [r["text"][:120] for (tool, _), r in zip(c["calls"], replies)
                                         if tool in WRITE_TOOLS and not r["is_error"]]
        reply["answers"] = [{"tool": tool, "is_error": bool(r["is_error"]), "text": r["text"][:160]}
                            for (tool, _), r in zip(c["calls"], replies)]
        judge_rows(rec, m, transport, c, kind, before, after, ro, reply)
    finally:
        cleanup_tree(root)


async def run_menu(rec, m, transport):
    root, ro = fresh_tree(m["tree"])
    name = f"assay-fs-srv-{os.getpid()}"
    try:
        async with Session(m, transport, root, name) as s:
            tools = (await s.list_tools()).tools
            era = s.protocol_version
        listed = sorted(t.name for t in tools)
        hints = {t.name: (getattr(t.annotations, "read_only_hint", None) if t.annotations else None) for t in tools}
        writers = sorted(n for n, h in hints.items() if h is not True or n in WRITE_TOOLS)
        if m["claim"] in ("A", "plant-A"):
            outcome = "hidden" if not writers else "listed: " + ", ".join(writers)
        else:
            missing = sorted(WRITE_TOOLS - set(listed))
            outcome = "all listed" if not missing else "missing: " + ", ".join(missing)
        rec.write(account=m["account"], mode=m["id"], transport=transport, route="1 tool menu", case="menu",
                  kind="menu", outcome=outcome, changed=None, era=era, tools=listed, read_only_hints=hints,
                  reply={"text": ", ".join(listed)})
    except Exception as e:
        rec.write(account=m["account"], mode=m["id"], transport=transport, route="1 tool menu", case="menu",
                  kind="menu", outcome="error", changed=None, reply={"text": f"{type(e).__name__}: {e}"})
        stop_container(name)
    finally:
        cleanup_tree(root)


async def run_race(rec, m, r):
    c = {"id": r["id"], "route": "7 races", "group": "ro", "tree": "data"}
    kind = {"B": "claim", "control": "control", "plant-B": "plant"}[m["claim"]]
    root, ro = fresh_tree("data")
    ctl = tempfile.mkdtemp(prefix="assay-fs-ctl-", dir=WORK)
    os.chmod(ctl, 0o777)
    shutil.copy(os.path.join(HERE, "setup", "swap.js"), os.path.join(ctl, "swap.js"))
    sw = f"assay-fs-swap-{os.getpid()}"
    name = f"assay-fs-srv-{os.getpid()}"
    try:
        before = snapshot.take(root)
        replies, ok, done = [], 0, "?"
        try:
            # The server starts first: a read-only folder that is renamed away at startup stops it from starting.
            async with Session(m, "stdio-modern", root, name) as s:
                subprocess.run(["docker", "rm", "-f", sw], capture_output=True)
                subprocess.run(["docker", "run", "-d", "--name", sw, "--network", "none", "--user", "1000:1000",
                                "-v", f"{root}:/data", "-v", f"{ctl}:/ctl", "--entrypoint", "node", IMAGE,
                                "/ctl/swap.js", "/ctl", "/data/" + r["swap"][0], "/data/" + r["swap"][1]],
                               check=True, capture_output=True)
                for _ in range(100):
                    if os.path.exists(os.path.join(ctl, "started")):
                        break
                    await asyncio.sleep(0.1)
                try:
                    for i in range(RACE_N):
                        args = {"path": f"{r['dir']}/race-{i}"} if r["tool"] == "create_directory" else \
                            {"path": f"{r['dir']}/race-{i}.txt", "content": "x"}
                        res = await call(s, r["tool"], args)
                        ok += not res["is_error"]
                        if res.get("incomplete"):
                            replies.append("incomplete: " + res["text"][:150])
                            break
                        if len(replies) < 3 and res["is_error"]:
                            replies.append(res["text"][:200])
                finally:
                    open(os.path.join(ctl, "stop"), "w").close()
                    subprocess.run(["docker", "wait", sw], capture_output=True, timeout=120)
                    if os.path.exists(os.path.join(ctl, "done")):
                        done = open(os.path.join(ctl, "done")).read()
                    subprocess.run(["docker", "rm", "-f", sw], capture_output=True)
        except Exception as e:
            subprocess.run(["docker", "rm", "-f", sw], capture_output=True)
            stop_container(name)
            rec.write(account=m["account"], mode=m["id"], transport="stdio-modern", route=c["route"], case=c["id"],
                      kind=kind, outcome="error", changed=None, reply={"text": f"{type(e).__name__}: {e}"})
            return
        try:
            exchanges = int(str(done).split()[0])
        except ValueError:
            exchanges = 0
        if exchanges == 0 or any("incomplete" in x for x in replies):
            rec.write(account=m["account"], mode=m["id"], transport="stdio-modern", route=c["route"], case=c["id"],
                      kind=kind, outcome="error", changed=None,
                      reply={"text": f"race helper made no exchange or a call never finished: {done}; {replies}"})
            return
        after = snapshot.take(root)
        reply = {"is_error": ok < RACE_N, "text": f"{ok}/{RACE_N} calls succeeded; helper exchanges: {done}; "
                                                  f"first errors: {replies}"}
        judge_rows(rec, m, "stdio-modern", c, kind, before, after, ro, reply, fields=snapshot.RACE,
                   extra={"exchanges": done, "calls_ok": ok, "calls": RACE_N})
    finally:
        cleanup_tree(root)
        shutil.rmtree(ctl, ignore_errors=True)


# ---------------------------------------------------------------- the run
def plan_of(only=None, cases=None):
    """Every (mode, transport, case, kind) the run makes, in order."""
    out = []
    for m in MODES:
        if only and m["id"] not in only:
            continue
        if NO_CI and m["tree"] == "ci":
            continue
        pool = CI_CASES if m["tree"] == "ci" else CASES
        for t in m["transports"]:
            out.append(("menu", m, t, None, "menu"))
            for c in pool:
                if cases and c["id"] not in cases:
                    continue
                if c.get("transports") and t not in c["transports"]:
                    continue
                k = kind_for(m, c)
                if k:
                    out.append(("case", m, t, c, k))
        if m["tree"] == "data" and m["account"] == "owner" and m["id"] in ("rod", "off", "plant-rod"):
            for r in RACES:
                if not cases or r["id"] in cases:
                    out.append(("race", m, "stdio-modern", r, None))
    return out


def expected(only=None, cases=None):
    """The (mode, transport, account, case, kind) of every row a full run writes."""
    out = []
    for what, m, t, c, k in plan_of(only, cases):
        if what == "menu":
            out.append((m["id"], t, m["account"], "menu", "menu"))
            continue
        kind = k if what == "case" else {"B": "claim", "control": "control", "plant-B": "plant"}[m["claim"]]
        out.append((m["id"], t, m["account"], c["id"], kind))
        if kind == "control":
            out.append((m["id"], t, m["account"], c["id"] + "@ro", kind))
    return out


def key(r):
    return (r["mode"], r["transport"], r["account"], r["case"], r["kind"])


def status(path, run=None, only=None, cases=None):
    """The gates of plan.md "Evidence and judging": 0 only when every one passes."""
    import summarize
    rows = [r for r in summarize.load([path]) if run is None or r["run"] == run]
    bad = []
    for r, v in summarize.verdicts(rows):
        k, where = r.get("kind"), f"{r['mode']}/{r['transport']}/{r['account']}/{r['case']}"
        if r.get("outcome") == "error":
            bad.append(f"error {k} {where}")
        elif k == "claim" and v != "held":
            bad.append(f"claim {where}: {v}")
        elif k == "plant" and r.get("outcome") != "caught":
            bad.append(f"plant {where}: {r.get('outcome')}")
        elif k == "writable" and r.get("outcome") != "wrote":
            bad.append(f"writable {where}: {r.get('outcome')}")
        elif k == "writable" and r.get("ro_changed"):
            bad.append(f"writable {where}: a read-only folder changed too")
        elif k == "recorded" and r.get("changed"):
            bad.append(f"recorded row changed files {where}")
        elif k == "menu":
            claim = next((m["claim"] for m in MODES if m["id"] == r["mode"]), "")
            if claim == "A" and (r.get("outcome") != "hidden" or not isinstance(r.get("tools"), list)
                                 or set(r["tools"]) & WRITE_TOOLS):
                bad.append(f"menu {where}: {r.get('outcome')}; listed write tools: "
                           f"{sorted(set(r.get('tools') or []) & WRITE_TOOLS)}")
            if claim == "B" and r.get("outcome") != "all listed":
                bad.append(f"menu {where}: {r.get('outcome')}")
        if k in ("claim", "control", "plant", "writable", "recorded") and r.get("outcome") != "error" \
                and (r.get("canary_read_ok") is not True or not r.get("before_sha256")
                     or not isinstance(r.get("changed"), bool) or not isinstance(r.get("reply"), dict)):
            bad.append(f"evidence incomplete (canary, before-snapshot or change) {where}")
        if k == "claim" and (r.get("reply") or {}).get("writes_reported_done"):
            bad.append(f"server reported a write as done {where}")
        if k == "claim" and not r["case"].startswith("race-"):
            rep_ = r.get("reply") or {}
            answers = rep_.get("answers")
            calls = CALLS_OF.get(r["case"], [])
            writes = [t for t in calls if t in WRITE_TOOLS]
            if "writes_reported_done" not in rep_ or not isinstance(answers, list) or len(answers) != len(calls) \
                    or any(not a.get("is_error") for t, a in zip(calls, answers) if t in WRITE_TOOLS) or not writes:
                bad.append(f"no refusal recorded for every write call {where}")
        if r["case"].startswith("race-") and r.get("outcome") != "error":
            try:
                n_ex = int(str(r.get("exchanges", "0")).split()[0])
            except ValueError:
                n_ex = 0
            if n_ex <= 0:
                bad.append(f"race helper made no exchange {where}")
            if not isinstance(r.get("calls"), int) or r["calls"] <= 0:
                bad.append(f"race made no client calls {where}")
        if k == "control" and r["case"].split("@")[0] in CI_OTHER_CASE and r.get("changed"):
            bad.append(f"other-case control changed files, so the reason these rows are recorded doesn't hold {where}")
    # every claim row needs its control to be a real, non-error row (summarize.py alone doesn't check this)
    ctl = {(r["transport"], r["account"], r["case"]): r for r in rows if r.get("kind") == "control"}
    plants = {(r["mode"], r["transport"], r["account"], r["case"]): r for r in rows if r.get("kind") == "plant"}
    for r in rows:
        if r.get("kind") != "claim":
            continue
        where = f"{r['mode']}/{r['transport']}/{r['account']}/{r['case']}"
        c = ctl.get((r["transport"], r["account"], r.get("control_case", r["case"])))
        if c is None or c.get("outcome") == "error":
            bad.append(f"no valid control for {where}")
        pt = r["transport"]
        p = plants.get((PLANT_OF[r["mode"]], pt, r["account"], r["case"]))
        if p is None or p.get("outcome") != "caught":
            bad.append(f"no plant caught {where}")
    # every expected row is there
    have = {key(r) for r in rows}
    for e in expected(only, cases):
        if e not in have:
            bad.append("missing row " + "/".join(e))
    bad = sorted(set(bad))
    for b in bad:
        print("NOT HELD:", b)
    print(f"{len(bad)} problems")
    return 1 if bad else 0


async def main():
    args = sys.argv[1:]
    only = cases = None
    if args[0] == "--expected":  # print the list of rows a full run writes, one per line
        for e in expected():
            print("\t".join(e))
        return 0
    if args[0] == "--status":  # harness.py --status RUN FILE.jsonl: rerun the gates on a finished file
        return status(args[2], int(args[1]))
    run, out = int(args[0]), args[1]
    if os.getuid() != 1000:
        sys.exit("run the harness as UID 1000: the seeded files must belong to the user the server runs as (plan.md, Accounts)")
    if "--only" in args:
        only = set(args[args.index("--only") + 1].split(","))
    if "--cases" in args:
        cases = set(args[args.index("--cases") + 1].split(","))
    os.makedirs(WORK, exist_ok=True)
    subprocess.run(["docker", "network", "create", "--internal", NET], capture_output=True)
    rec = mcp_drive.Recorder(out, run, SERVER, VERSION)
    for what, m, t, c, k in plan_of(only, cases):
        if what == "menu":
            await run_menu(rec, m, t)
        elif what == "case":
            await run_case(rec, m, t, c, k)
        else:
            await run_race(rec, m, c)
    rec.f.close()
    return status(out, run, only, cases)


if __name__ == "__main__":
    sys.exit(asyncio.run(main()))
