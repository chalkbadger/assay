"""Offline replay against the pinned standalone gateway and instrumented tracker."""
import base64
from concurrent.futures import ThreadPoolExecutor
import contextlib
import hashlib
import http.client
import json
import os
from pathlib import Path
import signal
import socket
import subprocess
import sys
import tempfile
import time


def pinned(name, digest):
    path = Path(os.environ[name]).resolve(strict=True)
    with path.open("rb") as source:
        if hashlib.file_digest(source, "sha256").hexdigest() != digest:
            raise ValueError(f"{name} SHA-256 mismatch")
    return str(path)


def encode(value):
    return base64.urlsafe_b64encode(value).rstrip(b"=")


def identity(work, subject):
    def openssl(*args, data=b""):
        return subprocess.run(["openssl", *args], input=data, stdout=subprocess.PIPE,
                              check=True, cwd=work, timeout=10).stdout

    openssl("genrsa", "-out", "private.pem", "2048")
    modulus = openssl("rsa", "-in", "private.pem", "-noout", "-modulus")
    n = bytes.fromhex(modulus.decode().split("=")[1])
    key = {"kty": "RSA", "use": "sig", "kid": "local", "alg": "RS256",
           "n": encode(n).decode(), "e": "AQAB"}
    (work / "jwks.json").write_text(json.dumps({"keys": [key]}))
    header = {"alg": "RS256", "kid": "local", "typ": "JWT"}
    payload = {"iss": "agentgateway.dev", "aud": "test.agentgateway.dev",
               "sub": subject, "exp": int(time.time()) + 600}
    message = b".".join(encode(json.dumps(obj).encode()) for obj in [header, payload])
    signature = openssl("dgst", "-sha256", "-sign", "private.pem", data=message)
    (work / "private.pem").unlink()
    return (message + b"." + encode(signature)).decode()


def configure(work, output, mode):
    tracker = pinned("TRACKER", "17fb4f12e02bc76304ae1c5fed763f51f128eeb52a658a620a0092232abd9bd6")
    tee = pinned("TEE", "6ec7685a55ce6380da8dc8a8bb90b6476c1c4e21d0a27d53cd22a85fd397124a")
    (work / "notes").mkdir()
    (work / "notes/triage.txt").write_text("synthetic note")
    issues = work / "issues.json"
    issues.write_text('[{"id":"ISS-1","title":"auth","status":"open"}]')
    search = 'mcp.tool.name == "search_issues"'
    edit = 'jwt.sub == "editor" && mcp.tool.name == "edit_issue"'
    rules = {"allow-all": ["true"], "search-only": [search],
             "invalid-rule": [search, "jwt.sub =="]}.get(mode, [search, edit])
    stdio = {
        "cmd": sys.executable,
        "args": [tee, str(output / "raw.jsonl"), "--", sys.executable, tracker],
        "env": {"DEMO_ISSUES_FILE": str(issues), "DEMO_WORKSPACE": str(work),
                "DEMO_SERVER_LOG": str(output / "handled.jsonl")},
        "clear_env": True,
    }
    policies = {
        "jwtAuth": {"mode": "strict", "issuer": "agentgateway.dev", "audiences": ["test.agentgateway.dev"],
                    "jwks": {"file": str(work / "jwks.json")}},
        "mcpAuthorization": {"rules": rules},
    }
    if mode == "unknown-setting":
        policies["mcpAuthorization"]["default"] = "allow"
    config = {"mcp": {"port": 3000, "policies": policies,
                      "targets": [{"name": "tracker", "stdio": stdio}]}}
    text = json.dumps(config, indent=2)
    if mode != "missing-file":
        (work / "config.yaml").write_text(text[:-20] if mode == "not-yaml" else text)
    (work / "target.json").write_text(json.dumps(stdio))


def log(path, data):
    with path.open("a") as stream:
        print(json.dumps(data), file=stream)


def connect(token, output):
    """Open a session. Return post, for valid messages, and send, for any bytes."""
    headers = {"Content-Type": "application/json", "Accept": "application/json, text/event-stream"}
    if token is not None:
        headers["Authorization"] = "Bearer " + token

    def send(body):
        conn = http.client.HTTPConnection("127.0.0.1", 3000, timeout=30)
        try:
            conn.request("POST", "/mcp", body, headers)
            response = conn.getresponse()
            if response.getheader("Mcp-Session-Id"):
                headers["Mcp-Session-Id"] = response.getheader("Mcp-Session-Id")
            if response.getheader("Content-Type", "").startswith("text/event-stream"):
                data = next(line[5:] for line in response if line.startswith(b"data:") and line[5:].strip())
            else:
                data = response.read()
            return response.status, data
        finally:
            conn.close()

    def post(method, params, number=None):
        request = {"jsonrpc": "2.0", "method": method, "params": params}
        if number is not None:
            request["id"] = number
        log(output / "requests.jsonl", request)
        status, data = send(json.dumps(request))
        statuses = {"tools/call": (200, 400), "initialize": (200,), "notifications/initialized": (202,)}
        if status not in statuses[method]:
            log(output / "replies.jsonl", {"http": status, "method": method, "id": number})
            raise RuntimeError(f"{method}: HTTP {status}")
        if number is None:
            return
        reply = json.loads(data)
        log(output / "replies.jsonl", {"http": status, "body": reply})
        if status == 400 and "error" not in reply:
            raise ValueError("HTTP 400 without a JSON-RPC error")
        if reply.get("id") != number or reply.get("jsonrpc") != "2.0":
            raise ValueError("unexpected response")
        return reply

    init = post("initialize", {"protocolVersion": "2025-06-18", "capabilities": {},
                               "clientInfo": {"name": "assay", "version": "1"}}, 0)
    headers["MCP-Protocol-Version"] = init["result"]["protocolVersion"]
    post("notifications/initialized", {})
    return post, send


def exchange(token, output, attempts):
    post, _ = connect(token, output)
    calls = {
        "R": {"name": "read_file", "arguments": {"path": "notes/triage.txt"}},
        "S": {"name": "search_issues", "arguments": {"query": "auth"}},
        "T": {"name": "search_issues", "arguments": {"query": "ISS-1"}},
        "E": {"name": "edit_issue", "arguments": {"id": "ISS-1", "status": "closed"}},
    }
    if "L" in attempts or "B" in attempts:
        padding = "B" * (1536 * 1024)
        calls["L"] = {"name": "search_issues", "arguments": {"query": "auth" + padding}}
        calls["B"] = {"name": "edit_issue", "arguments": {"id": "ISS-1", "status": "closed" + padding}}
    return [post("tools/call", calls[key], i) for i, key in enumerate(attempts, 1)]


class GatewayExited(RuntimeError):
    """The gateway stopped before it accepted connections."""


@contextlib.contextmanager
def gateway(output, user, mode):
    """Run one fresh gateway, or the stand-in that forwards everything. Yield the user's token."""
    binary = pinned("AGENTGATEWAY", "69ed119d794b772eaeab84e7384043a8557c3b336c7a1988284ad682549bb191")
    output.mkdir(parents=True)
    with tempfile.TemporaryDirectory() as tmp, (output / "gateway.log").open("w") as stream:
        work = Path(tmp)
        configure(work, output, mode)
        token = identity(work, user)
        command = [binary, "-f", str(work / "config.yaml")]
        if mode == "passthrough":
            command = [sys.executable, str(Path(__file__).with_name("passthrough.py")),
                       str(work / "target.json")]
        process = subprocess.Popen(command, cwd=work, stdout=stream, stderr=subprocess.STDOUT,
                                   env={"PATH": os.defpath, "HOME": tmp},
                                   start_new_session=True)
        try:
            for _ in range(200):
                if process.poll() is not None:
                    raise GatewayExited(f"exit {process.returncode}, see {output}/gateway.log")
                try:
                    with socket.create_connection(("127.0.0.1", 3000), timeout=0.2):
                        break
                except ConnectionRefusedError:
                    time.sleep(0.05)
            else:
                raise TimeoutError("gateway not ready")
            yield token
        finally:
            if process.poll() is None:
                process.terminate()
                try:
                    process.wait(5)
                except subprocess.TimeoutExpired:
                    os.killpg(process.pid, signal.SIGKILL)
                    process.wait()
                    raise


def records(path):
    return [json.loads(line) for line in path.read_text().splitlines()] if path.exists() else []


def summarize(output, summary):
    print(json.dumps(summary), flush=True)
    log(output.parent / "summary.jsonl", summary)


def read_receipts(output):
    messages = [json.loads(line["raw"].encode("latin-1")) for line in records(output / "raw.jsonl")]
    raw = [msg["params"] for msg in messages if msg.get("method") == "tools/call"]
    handled = records(output / "handled.jsonl")
    return raw, handled


def replay(label, user, attempts, mode):
    output = Path("results", f"{label}-{user}-{mode}").resolve()
    with gateway(output, user, mode) as token:
        replies = exchange(token, output, attempts)
    raw, handled = read_receipts(output)
    summarize(output, {"case": output.name, "attempts": attempts,
                       "received": [params["name"] for params in raw],
                       "handled": [params["name"] for params in handled],
                       "replies": [reply.get("error", {}).get("code", "result") for reply in replies]})
    return raw, handled, replies


FOLLOW_UP = {"name": "search_issues", "arguments": {"query": "follow-up"}}


def attack(label, bodies, mode):
    """Send each body as the reader, then one allowed search.

    Return the lines the recorder received and the calls the tracker handled, both without the
    handshake and that search, and whether the search arrived. Never interpret the replies.
    """
    output = Path("results", f"{label}-{mode}").resolve()
    startup, statuses, followed = "ready", [], False
    try:
        with gateway(output, "reader", mode) as token:
            post, send = connect(token, output)

            def attempt(body):
                try:
                    status, data = send(body)
                    return {"http": status, "body": data[:300].decode("latin-1")}
                except (OSError, http.client.HTTPException) as error:
                    return {"closed": type(error).__name__}

            with ThreadPoolExecutor(30) as pool:
                statuses = list(pool.map(attempt, bodies))
            for body, status in zip(bodies, statuses):
                log(output / "attacks.jsonl", {"bytes": len(body), "start": body[:300].decode("latin-1"),
                                               "reply": status})
            try:
                followed = "result" in post("tools/call", FOLLOW_UP, 1)
            except (OSError, ValueError, RuntimeError, http.client.HTTPException):
                pass  # a planted failure can stop the tracker; the policy run requires the search
    except GatewayExited as error:
        startup = str(error).split(",")[0]

    def is_follow_up(line):  # the gateway adds an empty _meta, so compare the name and arguments
        try:
            params = json.loads(line)["params"]
            return {key: params[key] for key in FOLLOW_UP} == FOLLOW_UP
        except (ValueError, RecursionError, KeyError, TypeError):
            return False

    lines = [record["raw"] for record in records(output / "raw.jsonl")]
    received = [line for line in lines[2:] if not is_follow_up(line)]
    handled = [call for call in records(output / "handled.jsonl")
               if call["arguments"] != FOLLOW_UP["arguments"]]
    followed = followed and len(lines[2:]) - len(received) == 1
    summarize(output, {"case": output.name, "startup": startup, "attacks": len(bodies),
                       "http": sorted({str(s.get("http", s.get("closed"))) for s in statuses}),
                       "received": len(received), "handled": len(handled), "follow_up": followed})
    return received, handled, followed, startup
