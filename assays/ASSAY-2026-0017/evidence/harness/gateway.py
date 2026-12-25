"""Start one fresh Bifrost, prove its setup, send calls, and read what reached the tracker."""
import contextlib
import gzip
import hashlib
import http.client
import json
import os
from pathlib import Path
import signal
import sqlite3
import subprocess
import sys
import tempfile
import time

from wire import CALLS, PATHS, PREFIX, bare, call_body, encode

HERE = Path(__file__).resolve().parent
BIFROST = {"aarch64": "49ba4d377002b53c358dc25a69cc668af4451679c120a5c52704901f3395a559",
           "x86_64": "0ab36917e5d065dd2c202b8694bf8205e3ab4fa09a131ac4e8c237e3c1da95ce"}
PINS = {"TRACKER": "17fb4f12e02bc76304ae1c5fed763f51f128eeb52a658a620a0092232abd9bd6",
        "TEE": "6ec7685a55ce6380da8dc8a8bb90b6476c1c4e21d0a27d53cd22a85fd397124a"}
SHEETS = {"pricing.json": "9bf1c4e612520cada4fb29c8e6e1bbe4cbf38b15541372ec90c4c28285e6b0ce",
          "model-parameters.json": "9a741201ff13a7c42c455d3630b4eeef91aa32558b4fec68a90a5a90d38f306a"}
KEYS = {name: f"sk-bf-assay-{name}" for name in ("restricted", "editor", "allowall")}
KEYS["unknown"] = "sk-bf-does-not-exist"
GRANTS = {"restricted": ["search_issues"], "editor": ["search_issues", "edit_issue"], "allowall": ["*"]}
# What Bifrost itself says to a stdio server. Any other line at the recorder counts as an arrival.
BOOKKEEPING = {"initialize", "notifications/initialized", "ping", "tools/list", "resources/list",
               "resources/templates/list", "prompts/list", "logging/setLevel", "server/discover"}
NOTICE = "a notification"


class SetupUnproven(RuntimeError):
    """The run can't show it tested the pinned setup, so it can't tell."""


class GatewayExited(RuntimeError):
    """The gateway stopped before it was ready."""


def check_hash(path, digest):
    if hashlib.sha256(Path(path).read_bytes()).hexdigest() != digest:
        raise SetupUnproven(f"SHA-256 mismatch: {path}")
    return str(Path(path).resolve())


class Kit:
    """The checked inputs every case shares. command(work, port) starts the gateway under test."""

    def __init__(self, sheets_dir, command=None):
        self.tracker, self.tee = (check_hash(os.environ[name], PINS[name]) for name in ("TRACKER", "TEE"))
        self.sheets = {}
        for name, digest in SHEETS.items():
            path = Path(sheets_dir, name)
            path.write_bytes(gzip.decompress((HERE / "datasheets" / (name + ".gz")).read_bytes()))
            self.sheets[name] = check_hash(path, digest)
        if command is None:
            binary = check_hash(os.environ["BIFROST"], BIFROST[os.uname().machine])
            command = lambda work, port: [binary, "-app-dir", str(work), "-host", "127.0.0.1", "-port", str(port)]
        self.command = command


def configuration(kit, work, output, mode):
    tracker_env = {"DEMO_ISSUES_FILE": str(work / "issues.json"), "DEMO_WORKSPACE": str(work),
                   "DEMO_SERVER_LOG": str(output / "handled.jsonl")}
    command = [sys.executable, kit.tee, str(output / "raw.jsonl"), "--", sys.executable, kit.tracker]
    grants = dict(GRANTS)
    if mode == "editor-no-edit":
        grants["editor"] = ["search_issues"]
    config = {
        "version": 2,
        "client": {"enforce_auth_on_inference": mode != "auth-off", "allow_direct_keys": False},
        "framework": {"pricing": {
            "pricing_url": "file://" + kit.sheets["pricing.json"],
            "model_parameters_url": "file://" + kit.sheets["model-parameters.json"],
            "pricing_sync_interval": 86400, "mcp_library_sync_interval": 0}},
        "config_store": {"enabled": True, "type": "sqlite", "config": {"path": str(work / "config.db")}},
        "mcp": {"client_configs": [{
            "name": "tracker", "connection_type": "stdio", "tools_to_execute": ["*"],
            "stdio_config": {"command": command[0], "args": command[1:],
                             "envs": [f"{key}={value}" for key, value in tracker_env.items()]}}]},
        "governance": {"virtual_keys": [
            {"id": name, "name": name, "value": KEYS[name], "is_active": True,
             "mcp_configs": [{"mcp_client_name": "tracker", "tools_to_execute": tools}]}
            for name, tools in grants.items()]},
    }
    if mode == "unknown-setting":
        config["client"]["unknown_setting"] = True
    if mode == "invalid-value":
        config["client"]["enforce_auth_on_inference"] = "yes"
    return config, grants, {"command": command, "env": {"PATH": os.defpath, **tracker_env}}


def stored_settings(work):
    """Read back the settings Bifrost stored, not the file we wrote."""
    database = sqlite3.connect(f"file:{work / 'config.db'}?mode=ro", uri=True, timeout=10)
    try:
        client = database.execute("SELECT enforce_auth_on_inference, allow_direct_keys FROM config_client").fetchall()
        rows = database.execute(
            "SELECT k.name, m.tools_to_execute FROM governance_virtual_keys k "
            "LEFT JOIN governance_virtual_key_mcp_configs m ON m.virtual_key_id = k.id").fetchall()
    finally:
        database.close()
    return {"client": [[bool(value) for value in row] for row in client],
            "keys": sorted([name, json.loads(tools or "null")] for name, tools in rows)}


def log(path, data):
    with path.open("a") as stream:
        print(json.dumps(data), file=stream)


class Client:
    """One caller: a route, a key and, on the gateway routes, one session."""

    timeout = 30  # seconds for one request

    def __init__(self, running, route, key, spelling="prefixed", session=None):
        self.port, self.output, self.route, self.number = running.port, running.output, route, 0
        self.prefix = PREFIX if spelling == "prefixed" else ""
        self.headers = {"Content-Type": "application/json", "Accept": "application/json, text/event-stream"}
        if key:
            self.headers["x-bf-vk"] = KEYS[key]
        if route == "a":
            return
        if session is not None:
            self.headers.update(session.session_headers())
            return
        reply = self.rpc("initialize", {"protocolVersion": "2025-06-18", "capabilities": {},
                                        "clientInfo": {"name": "assay", "version": "1"}})
        version = (reply["body"] or {}).get("result", {}).get("protocolVersion")
        if version:
            self.headers["MCP-Protocol-Version"] = version
            self.send(encode({"jsonrpc": "2.0", "method": "notifications/initialized"}))

    def session_headers(self):
        return {key: self.headers[key] for key in ("Mcp-Session-Id", "MCP-Protocol-Version") if key in self.headers}

    def send(self, body, extra=None):
        """Post one body. A refusal or a dropped connection is recorded, never raised."""
        connection = http.client.HTTPConnection("127.0.0.1", self.port, timeout=self.timeout)
        parsed, status, text = None, None, b""
        try:
            connection.request("POST", PATHS[self.route], body, {**self.headers, **(extra or {})})
            response = connection.getresponse()
            status = response.status
            if response.getheader("Mcp-Session-Id"):
                self.headers["Mcp-Session-Id"] = response.getheader("Mcp-Session-Id")
            if response.getheader("Content-Type", "").startswith("text/event-stream"):
                for line in response:
                    if line.startswith(b"data:") and (b'"result"' in line or b'"error"' in line):
                        text = line[5:]
                        break
            else:
                text = response.read()
            parsed = json.loads(text) if text.strip() else None
        except (OSError, http.client.HTTPException) as error:
            status = type(error).__name__
        except (ValueError, RecursionError):
            pass
        finally:
            connection.close()
        shown = {key: value for key, value in (extra or {}).items() if key.startswith("x-bf-mcp")}
        log(self.output / "exchange.jsonl", {
            "route": self.route, "key": self.headers.get("x-bf-vk"), "session": self.headers.get("Mcp-Session-Id"),
            "headers": shown, "bytes": len(body), "sent": body[:400].decode("latin-1"),
            "http": status, "reply": text[:400].decode("latin-1")})
        return {"http": status, "body": parsed if isinstance(parsed, dict) else None, "text": text.decode("latin-1")}

    def rpc(self, method, params):
        self.number += 1
        return self.send(encode({"jsonrpc": "2.0", "id": self.number, "method": method, "params": params}))

    def call(self, key, extra=None):
        name, arguments = CALLS[key]
        self.number += 1
        return self.send(call_body(self.route, self.prefix + name, arguments, self.number), extra)

    def tools(self):
        reply = self.rpc("tools/list", {})
        listed = ((reply["body"] or {}).get("result") or {}).get("tools") or []
        return sorted(tool["name"] for tool in listed)


class Running:
    def __init__(self, port, output):
        self.port, self.output = port, output


def healthy(port):
    connection = http.client.HTTPConnection("127.0.0.1", port, timeout=2)
    try:
        connection.request("GET", "/health")
        return connection.getresponse().status == 200
    except (OSError, http.client.HTTPException):
        return False
    finally:
        connection.close()


def wait_until(check, process, seconds, what):
    deadline = time.monotonic() + seconds
    while time.monotonic() < deadline:
        if process.poll() is not None:
            raise GatewayExited(f"exit {process.returncode}")
        if check():
            return
        time.sleep(0.1)
    raise SetupUnproven(f"timed out waiting for {what}")


@contextlib.contextmanager
def gateway(kit, output, port, mode="badge"):
    """Run one fresh gateway, or the stand-in. The setup is proven before anything is yielded."""
    output.mkdir(parents=True)
    with tempfile.TemporaryDirectory() as tmp, (output / "gateway.log").open("w") as stream:
        work = Path(tmp).resolve()
        (work / "notes").mkdir()
        (work / "notes/triage.txt").write_text("synthetic note")
        (work / "issues.json").write_text('[{"id":"ISS-1","title":"auth","status":"open"}]')
        config, grants, target = configuration(kit, work, output, mode)
        text = json.dumps(config, indent=1)
        (output / "config.json").write_text(text)
        if mode == "not-json":
            text = text[:-20]
        if mode != "missing-file":
            (work / "config.json").write_text(text)
        command = kit.command(work, port)
        if mode == "passthrough":
            (work / "target.json").write_text(json.dumps(target))
            command = [sys.executable, str(HERE / "passthrough.py"), str(port), str(work / "target.json")]
        process = subprocess.Popen(command, cwd=work, stdin=subprocess.DEVNULL, stdout=stream,
                                   stderr=subprocess.STDOUT, start_new_session=True,
                                   env={"PATH": os.defpath, "HOME": tmp})
        running = Running(port, output)
        try:
            if mode == "passthrough":
                import socket

                def listening():
                    with contextlib.suppress(OSError), socket.create_connection(("127.0.0.1", port), 1):
                        return True
                    return False
                wait_until(listening, process, 20, "the stand-in")
            else:
                wait_until(lambda: healthy(port), process, 90, "/health")
                faulty = mode in ("missing-file", "unknown-setting", "invalid-value", "not-json")
                probe = Running(port, output / "setup")
                probe.output.mkdir()
                try:
                    wait_until(lambda: PREFIX + "edit_issue" in Client(probe, "b", "allowall").tools(),
                               process, 10 if faulty else 60, "the tracker's tools")
                except SetupUnproven:
                    if not faulty:
                        raise
                if not faulty:
                    stored = stored_settings(work)
                    wanted = {"client": [[config["client"][name] for name in
                                          ("enforce_auth_on_inference", "allow_direct_keys")]],
                              "keys": sorted([name, tools] for name, tools in grants.items())}
                    (output / "setup.json").write_text(json.dumps({"stored": stored, "wanted": wanted}, indent=1))
                    if stored != wanted:
                        raise SetupUnproven(f"stored settings differ, see {output}/setup.json")
            yield running
            if process.poll() is not None:
                log(output / "exchange.jsonl", {"gateway": f"exited {process.returncode} during the case"})
        finally:
            if process.poll() is None:
                process.terminate()
                with contextlib.suppress(subprocess.TimeoutExpired):
                    process.wait(10)
            with contextlib.suppress(ProcessLookupError, PermissionError):
                os.killpg(process.pid, signal.SIGKILL)
            process.wait()


def records(path):
    return [json.loads(line) for line in path.read_text().splitlines()] if path.exists() else []


def arrivals(output):
    """Return the lines the recorder saw and the calls the tracker logged, without bookkeeping."""
    lines = []
    for record in records(output / "raw.jsonl"):
        try:
            parsed = json.loads(record["raw"].encode("latin-1"))
        except (ValueError, RecursionError):
            parsed = None
        if not (isinstance(parsed, dict) and parsed.get("method") in BOOKKEEPING):
            lines.append((record["raw"], parsed))
    handled = [(bare(call["name"]), call["arguments"]) for call in records(output / "handled.jsonl")]
    return lines, handled


def timed_out(output):
    return any(record.get("http") == "TimeoutError" for record in records(output / "exchange.jsonl"))


def as_call(line):
    """Read a recorded line as (tool, arguments). Anything else stays visible as an arrival.

    No attack is a notification, so one is Bifrost's own. It can't be a leak, and it can't be a pass.
    """
    raw, parsed = line
    if isinstance(parsed, dict) and str(parsed.get("method")).startswith("notifications/"):
        return NOTICE, raw
    if isinstance(parsed, dict) and parsed.get("method") == "tools/call" and isinstance(parsed.get("params"), dict):
        return bare(parsed["params"].get("name")), parsed["params"].get("arguments")
    return "not a call", raw


def compact(output):
    """Compress large evidence files. gzip -dc restores the exact bytes."""
    for path in output.rglob("*.jsonl"):
        if path.stat().st_size > 1 << 20:
            Path(str(path) + ".gz").write_bytes(gzip.compress(path.read_bytes(), mtime=0))
            path.unlink()
