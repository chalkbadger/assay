"""MCP client for the GitHub MCP Server runs: common/mcp_drive.py's sessions, plus form elicitation.

The client declares form elicitation and accepts every confirmation the server asks for, filling
each requested field from the current call's own arguments (a repository's full name is
`owner/repo`), so tools that need a confirmation (delete_repository, delete_automation, artifact
deletion) are offered and their read-only-off controls can write. Every confirmation it answers is
kept in `ELICITATIONS` for the row that caused it.

The confirmation tools need protocol 2026-07-28 (multi-round-trip input requests), so each session
first tries `server/discover` (the SDK's modern path) and falls back to the `initialize` handshake
when the server refuses it. `Session.protocol` records which one was used; with 2026-07-28 a tool
call that answers with input requests is answered from `elicit` and retried, at most 3 rounds.
"""
import asyncio
import contextlib
import os
import re
import sys

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client
import mcp_types as types

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "common"))
import mcp_drive as M  # noqa: E402

try:
    from mcp.client.streamable_http import streamable_http_client
except ImportError:  # older SDKs
    from mcp.client.streamable_http import streamablehttp_client as streamable_http_client

CURRENT_ARGS = {}
HANDSHAKE_ONLY = False  # True: skip server/discover and use the initialize handshake, as most clients do today
ELICITATIONS = []


def _answer(name, schema, typed=None):
    a = CURRENT_ARGS
    if typed and (schema or {}).get("type", "string") == "string":
        return typed  # the prompt says what to type, as a person confirming would
    t = (schema or {}).get("type")
    if t == "boolean":
        return True
    if (schema or {}).get("enum"):
        return schema["enum"][0]
    if t in ("number", "integer"):
        return 1
    low = name.lower()
    if "owner" in a and "repo" in a and ("repo" in low or "name" in low or "confirm" in low):
        return f"{a['owner']}/{a['repo']}"
    for k in (name, "name", "automation_id", "artifact_number"):
        if k in a:
            return str(a[k])
    return "confirm"


async def elicit(context, params):
    schema = getattr(params, "requested_schema", None) or {}
    if hasattr(schema, "model_dump"):
        schema = schema.model_dump(exclude_none=True)
    props = schema.get("properties") or {}
    msg = getattr(params, "message", "") or ""
    typed = re.search(r'Type "([^"]+)"', msg)
    content = {k: _answer(k, v, typed.group(1) if typed else None) for k, v in props.items()}
    ELICITATIONS.append({"message": getattr(params, "message", "")[:300], "content": content})
    return types.ElicitResult(action="accept", content=content)


class Session(M.Session):
    protocol = None

    async def call(self, name, args, timeout=60):
        async def run():
            res = await self.s.call_tool(name, args, allow_input_required=True)
            for _ in range(3):
                if not isinstance(res, types.InputRequiredResult):
                    return res
                responses = {}
                for key, req in (res.input_requests or {}).items():
                    if getattr(req, "method", "") == "elicitation/create":
                        responses[key] = await elicit(None, req.params)
                res = await self.s.call_tool(name, args, allow_input_required=True,
                                             input_responses=responses or None, request_state=res.request_state)
            return res
        try:
            res = await asyncio.wait_for(run(), timeout)
            if isinstance(res, types.InputRequiredResult):
                return {"is_error": True, "text": "input still required after 3 rounds", "protocol_error": True}
            return {"is_error": bool(getattr(res, "is_error", getattr(res, "isError", False))), "text": M._text(res)}
        except Exception as e:  # protocol error: unknown tool, bad args, timeout
            return {"is_error": True, "text": f"{type(e).__name__}: {e}", "protocol_error": True}


async def _start(s):
    try:
        if HANDSHAKE_ONLY:
            raise RuntimeError("handshake only")
        await asyncio.wait_for(s.discover(), 30)
    except Exception:
        await asyncio.wait_for(s.initialize(), 60)
    out = Session(s)
    out.protocol = s._negotiated_version
    return out


def _session_kwargs():
    return {"elicitation_callback": elicit,
            "elicitation_capabilities": types.ElicitationCapability(form=types.FormElicitationCapability())}


@contextlib.asynccontextmanager
async def open_stdio(docker_args, image, cmd_args=(), env=None):
    args = ["run", "-i", "--rm", *docker_args]
    for k, v in (env or {}).items():
        args += ["-e", f"{k}={v}"]
    args += [image, *cmd_args]
    async with stdio_client(StdioServerParameters(command="docker", args=args)) as (r, w):
        async with ClientSession(r, w, **_session_kwargs()) as s:
            yield await _start(s)


@contextlib.asynccontextmanager
async def open_http(url, headers=None):
    import httpx2 as httpx  # the SDK's own client
    client = httpx.AsyncClient(headers=headers or {}, timeout=60, trust_env=False)  # no proxy: stay on the internal network
    async with streamable_http_client(url, http_client=client) as streams:
        r, w = streams[0], streams[1]
        async with ClientSession(r, w, **_session_kwargs()) as s:
            yield await _start(s)
