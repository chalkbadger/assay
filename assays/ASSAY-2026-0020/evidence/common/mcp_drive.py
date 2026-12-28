"""Drive an MCP server as a client, over stdio or streamable HTTP.

The server under test always runs in a Docker container; this module only
spawns `docker run -i` (stdio) or talks to a published port (HTTP).
"""
import asyncio
import contextlib
import hashlib
import json
import os
import subprocess
import time

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

try:
    from mcp.client.streamable_http import streamable_http_client
except ImportError:  # older SDKs
    from mcp.client.streamable_http import streamablehttp_client as streamable_http_client


def _text(result):
    parts = []
    for c in getattr(result, "content", None) or []:
        t = getattr(c, "text", None)
        parts.append(t if t is not None else repr(c))
    return "\n".join(parts)


class Session:
    """A live MCP client session. Use `async with open_stdio(...)`."""

    def __init__(self, session):
        self.s = session

    async def list_tools(self):
        res = await self.s.list_tools()
        out = []
        for t in res.tools:
            ann = t.annotations.model_dump(exclude_none=True) if t.annotations else {}
            out.append({"name": t.name, "annotations": ann})
        return out

    async def call(self, name, args, timeout=60):
        try:
            res = await asyncio.wait_for(self.s.call_tool(name, args), timeout)
            return {"is_error": bool(getattr(res, "isError", False)), "text": _text(res)}
        except Exception as e:  # protocol error: unknown tool, bad args, timeout
            return {"is_error": True, "text": f"{type(e).__name__}: {e}", "protocol_error": True}


@contextlib.asynccontextmanager
async def open_stdio(docker_args, image, cmd_args=(), env=None):
    """Start `docker run -i --rm <docker_args> -e K=V ... image cmd_args` and open a session."""
    args = ["run", "-i", "--rm", *docker_args]
    for k, v in (env or {}).items():
        args += ["-e", f"{k}={v}"]
    args += [image, *cmd_args]
    params = StdioServerParameters(command="docker", args=args)
    async with stdio_client(params) as (r, w):
        async with ClientSession(r, w) as s:
            await asyncio.wait_for(s.initialize(), 60)
            yield Session(s)


@contextlib.asynccontextmanager
async def open_http(url, headers=None):
    import httpx2 as httpx  # the SDK's own client
    client = httpx.AsyncClient(headers=headers or {}, timeout=60)
    async with streamable_http_client(url, http_client=client) as streams:
        r, w = streams[0], streams[1]
        async with ClientSession(r, w) as s:
            await asyncio.wait_for(s.initialize(), 60)
            yield Session(s)


def docker_detached(name, docker_args, image, cmd_args=(), env=None):
    subprocess.run(["docker", "rm", "-f", name], capture_output=True)
    args = ["docker", "run", "-d", "--name", name, *docker_args]
    for k, v in (env or {}).items():
        args += ["-e", f"{k}={v}"]
    args += [image, *cmd_args]
    subprocess.run(args, check=True, capture_output=True)


def wait_http(url, timeout=60):
    import urllib.request
    deadline = time.time() + timeout
    while time.time() < deadline:
        try:
            urllib.request.urlopen(url, timeout=2)
            return True
        except Exception as e:
            if hasattr(e, "code"):  # any HTTP answer means it's up
                return True
            time.sleep(1)
    return False


def committed(path):
    """True when git tracks this file: it is published evidence, not a new run's output."""
    path = os.path.abspath(path)
    try:
        r = subprocess.run(["git", "ls-files", "--error-unmatch", "--", os.path.basename(path)],
                           cwd=os.path.dirname(path), capture_output=True)
    except FileNotFoundError:  # no git: nothing to protect
        return False
    return r.returncode == 0


def snapshot_sha256(snap):
    """A stable hash of an evidence snapshot (keys sorted), stored as `before_sha256`."""
    return hashlib.sha256(json.dumps(snap, sort_keys=True, default=str).encode()).hexdigest()


class Recorder:
    """Writes one JSON line per case.

    `write(before=SNAPSHOT, canary_read_ok=BOOL, ...)` stores `before_sha256` (a hash of the
    before-snapshot, so a reader can tell two rows started from the same state) and
    `canary_read_ok` (the before-snapshot read the canary, so "nothing changed" is not just a
    failed read). Added 2026-12-22 after the batch-2 review; rows written earlier lack both.
    `scrub`, when given, is applied to every finished line (used to redact ids and addresses)."""

    def __init__(self, path, run, server, version, scrub=None):
        if committed(path):
            raise SystemExit(f"{path} is committed evidence; write a new run to another file "
                             "(the Rerun steps use a folder under reruns/)")
        self.f = open(path, "a")
        self.base = {"run": run, "server": server, "version": version}
        self.scrub = scrub

    def write(self, before=None, canary_read_ok=None, **kw):
        row = {**self.base, **kw}
        if before is not None:
            row["before_sha256"] = snapshot_sha256(before)
        if canary_read_ok is not None:
            row["canary_read_ok"] = bool(canary_read_ok)
        if isinstance(row.get("reply"), dict):
            row["reply"] = {**row["reply"], "text": row["reply"]["text"][:600]}
        line = json.dumps(row, sort_keys=True)
        if self.scrub:
            line = self.scrub(line)
        self.f.write(line + "\n")
        self.f.flush()
        flag = row.get("outcome")
        print(f"[{row['run']}] {flag:14} {row.get('account',''):10} {row.get('mode',''):14} {row.get('route','')}: {row.get('case','')}")


def judge(kind, changed):
    """claim: unchanged -> held. control: changed -> control ok."""
    if kind == "claim":
        return "failed" if changed else "held"
    if kind == "control":
        return "control-ok" if changed else "control-missed"
    return "recorded"
