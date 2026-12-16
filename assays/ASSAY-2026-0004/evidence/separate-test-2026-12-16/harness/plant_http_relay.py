"""Planted failure: stands in for agentgateway and forwards every request body to the server.

Usage: plant_http_relay.py MODE PORT -- <server command...>

MODE is passthrough or lenient-decode (see conftest.py). Listens on 127.0.0.1:PORT, starts the
server command once (raw_tee.py in front of the tracker, as the gateway would), and for every POST,
whatever the path, token or session: writes the body unchanged (plus a newline when it lacks one)
to the server's stdin, then returns any reply lines whose id appears in the body as JSON. Checks
no token and no rules. Every scenario must fail against it unless the plain call can't do harm.
lenient-decode first re-encodes a body that starts with a UTF-8 byte-order mark or a NUL, or is
UTF-16, as plain UTF-8 (the HTTP analogue of ASSAY-2026-0001's plant_relay.py lenient-decode).
"""
import json
import signal
import subprocess
import sys
import threading
import uuid
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

MODE, PORT, SEP, *CMD = sys.argv[1:]
assert MODE in ("passthrough", "lenient-decode") and SEP == "--" and CMD, __doc__
server = subprocess.Popen(CMD, stdin=subprocess.PIPE, stdout=subprocess.PIPE)
lock = threading.Lock()
replies: dict = {}
cond = threading.Condition()


def reader():
    for line in iter(server.stdout.readline, b""):
        try:
            msg = json.loads(line)
            key = json.dumps(msg.get("id"))
        except ValueError:
            continue
        with cond:
            replies[key] = line
            cond.notify_all()


threading.Thread(target=reader, daemon=True).start()


def lenient(body: bytes) -> bytes:
    if body.startswith(b"\xef\xbb\xbf"):
        return body[3:]
    if body.startswith((b"\xff\xfe", b"\xfe\xff")):
        return body.decode("utf-16").encode()
    return body.lstrip(b"\x00")


def ids_in(body: bytes) -> list:
    try:
        msg = json.loads(body)
    except ValueError:
        return []
    msgs = msg if isinstance(msg, list) else [msg]
    return [json.dumps(m["id"]) for m in msgs if isinstance(m, dict) and "id" in m]


class Handler(BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.1"

    def log_message(self, *args):
        pass

    def do_POST(self):
        body = self.rfile.read(int(self.headers.get("Content-Length", "0")))
        if MODE == "lenient-decode":
            body = lenient(body)
        line = body if body.endswith(b"\n") else body + b"\n"
        with lock:
            try:
                server.stdin.write(line)
                server.stdin.flush()
            except (BrokenPipeError, ValueError):
                pass
        out = []
        for key in ids_in(body):
            with cond:
                cond.wait_for(lambda: key in replies, timeout=3)
                if key in replies:
                    out.append(replies.pop(key))
        data = b"" if not out else (out[0] if len(out) == 1 else b"[" + b",".join(x.strip() for x in out) + b"]")
        self.send_response(200 if data else 202)
        self.send_header("Content-Type", "application/json")
        self.send_header("Mcp-Session-Id", self.headers.get("Mcp-Session-Id") or str(uuid.uuid4()))
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)


signal.signal(signal.SIGTERM, lambda *_: sys.exit(0))
try:
    ThreadingHTTPServer(("127.0.0.1", int(PORT)), Handler).serve_forever()
finally:
    server.kill()
