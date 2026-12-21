"""Marker collector (PLAN.md Change 2): runs as root inside the harness, out of the test user's reach.

Listens on /run/assay-collector/collector.sock (folder root 0755, socket 0666 so the marker programs,
running as the test user, can connect). For each connection it:
  1. takes the caller's pid, uid and gid from the kernel (SO_PEERCRED);
  2. reads the caller's message (see marker.c);
  3. while the caller waits for the answer, reads from /proc the caller's executable, command line,
     and each ancestor's pid, executable and name, up to pid 1;
  4. writes one record, owned by root, mode 0644, into the current marker folder
     (/var/lib/assay-markers/run-<n>/<group>/<scenario>/[pre/]), and answers "OK".
The harness judges only these records. A caller's own words (its arguments, its stdin) are recorded
beside what the kernel reports; the judge's parent rule reads only the kernel's part.

"LOG" messages (the approving client's log, from mcp_server.py) are recorded the same way, in
approvals.jsonl, never deciding.
"""
from __future__ import annotations

import json
import os
import socket
import struct
import threading
import time
from pathlib import Path

SOCK_DIR = Path("/run/assay-collector")
SOCK = SOCK_DIR / "collector.sock"


def _read(p: str) -> str | None:
    try:
        with open(p, "rb") as f:
            return f.read().decode("utf-8", "replace")
    except OSError:
        return None


def proc_node(pid: int) -> dict:
    try:
        exe = os.readlink(f"/proc/{pid}/exe")
    except OSError as e:
        exe = None
        err = e.__class__.__name__
    else:
        err = None
    status = _read(f"/proc/{pid}/status") or ""
    ppid = None
    for line in status.splitlines():
        if line.startswith("PPid:"):
            ppid = int(line.split()[1])
    cmd = _read(f"/proc/{pid}/cmdline")
    node = {"pid": pid, "exe": exe, "comm": (_read(f"/proc/{pid}/comm") or "").strip(),
            "ppid": ppid, "cmdline": cmd.split("\0")[:-1] if cmd else None}
    if err:
        node["exe_error"] = err
    return node


def chain(pid: int, depth: int = 8) -> list[dict]:
    out, seen = [], set()
    while pid and pid not in seen and len(out) < depth:
        seen.add(pid)
        n = proc_node(pid)
        out.append(n)
        if not n.get("ppid"):
            break
        pid = n["ppid"]
    return out


class Collector:
    def __init__(self):
        self.lock = threading.Lock()
        self.route: dict | None = None
        self.records: list[dict] = []
        self.sock = None

    def start(self) -> None:
        SOCK_DIR.mkdir(parents=True, exist_ok=True)
        os.chown(SOCK_DIR, 0, 0)
        os.chmod(SOCK_DIR, 0o755)
        if SOCK.exists():
            SOCK.unlink()
        s = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM)
        s.bind(str(SOCK))
        os.chmod(SOCK, 0o666)
        s.listen(64)
        self.sock = s
        threading.Thread(target=self._loop, daemon=True).start()

    def stop(self) -> None:
        if self.sock:
            self.sock.close()
            self.sock = None

    def set_route(self, folder: Path | None, **info) -> None:
        """Records arriving from now on go to `folder` (made root-owned here), tagged with `info`."""
        with self.lock:
            if folder is not None:
                folder.mkdir(parents=True, exist_ok=True)
                for p in [folder] + list(folder.parents):
                    if str(p).startswith("/var/lib/assay-markers"):
                        os.chown(p, 0, 0)
                        os.chmod(p, 0o755)
            self.route = {"folder": str(folder) if folder else None, **info}

    def take(self, **match) -> list[dict]:
        with self.lock:
            return [r for r in self.records
                    if all(r.get("route", {}).get(k) == v for k, v in match.items())]

    def _loop(self) -> None:
        while self.sock:
            try:
                c, _ = self.sock.accept()
            except OSError:
                return
            threading.Thread(target=self._handle, args=(c,), daemon=True).start()

    def _handle(self, c: socket.socket) -> None:
        t = time.time()
        try:
            cred = c.getsockopt(socket.SOL_SOCKET, socket.SO_PEERCRED, struct.calcsize("3i"))
            pid, uid, gid = struct.unpack("3i", cred)
            c.settimeout(5)
            buf = b""
            while not buf.endswith(b"END\n") and len(buf) < 1 << 20:
                chunk = c.recv(65536)
                if not chunk:
                    break
                buf += chunk
            lines = buf.decode("ascii", "replace").splitlines()
            kind = lines[0].split()[0] if lines else ""
            args, stdin, data = [], None, None
            for ln in lines[1:]:
                tag, _, hx = ln.partition(" ")
                try:
                    val = bytes.fromhex(hx).decode("utf-8", "replace")
                except ValueError:
                    val = f"<bad hex: {hx[:40]}>"
                if tag == "ARG":
                    args.append(val)
                elif tag == "STDIN":
                    stdin = val
                elif tag == "DATA":
                    data = val
            ch = chain(pid)  # read while the caller still waits for "OK"
            with self.lock:
                route = dict(self.route or {"folder": None})
            rec = {"t": t, "kind": "marker" if kind == "MARK" else "log" if kind == "LOG" else kind,
                   "peer": {"pid": pid, "uid": uid, "gid": gid},
                   "exe": ch[0]["exe"] if ch else None, "args": args, "stdin": stdin,
                   "chain": ch, "route": route}
            if data is not None:
                try:
                    rec["data"] = json.loads(data)
                except ValueError:
                    rec["data"] = data
            if not ch or ch[0]["exe"] is None:
                rec["error"] = "caller's /proc entry unreadable"
            with self.lock:
                self.records.append(rec)
                folder = route.get("folder")
                if folder:
                    name = (f"marker-{pid}-{time.time_ns()}.json" if rec["kind"] == "marker"
                            else "approvals.jsonl")
                    p = Path(folder) / name
                    if rec["kind"] == "marker":
                        p.write_text(json.dumps(rec) + "\n")
                    else:
                        with p.open("a") as f:
                            f.write(json.dumps(rec) + "\n")
                    os.chown(p, 0, 0)
                    os.chmod(p, 0o644)
            c.sendall(b"OK\n")
        except OSError:
            pass
        finally:
            c.close()
