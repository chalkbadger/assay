"""Planted failure: stands in for the gateway, ignores the policy and forwards every body unchanged.

Usage: passthrough.py TARGET.json, the stdio target the gateway would have started.
"""
from http.server import BaseHTTPRequestHandler
import json
import select
import socketserver
import subprocess
import sys
import threading

with open(sys.argv[1]) as source:
    target = json.load(source)
server = subprocess.Popen([target["cmd"], *target["args"]], env=target["env"],
                          stdin=subprocess.PIPE, stdout=subprocess.PIPE)
lock = threading.Lock()


def reply_to(body):
    """Return the tracker's reply, or nothing when none is due or an attack stopped the tracker."""
    try:
        message = json.loads(body)
    except (ValueError, RecursionError):
        return b""
    if isinstance(message, dict) and "id" in message and select.select([server.stdout], [], [], 2)[0]:
        return server.stdout.readline()
    return b""


class Relay(BaseHTTPRequestHandler):
    def do_POST(self):
        body = self.rfile.read(int(self.headers["Content-Length"]))
        with lock:
            try:
                server.stdin.write(body + b"\n")
                server.stdin.flush()
                reply = reply_to(body)
            except BrokenPipeError:
                reply = b""
        self.send_response(200 if reply else 202)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(reply)))
        self.end_headers()
        self.wfile.write(reply)

    def log_message(self, *args):
        pass


class Server(socketserver.ThreadingTCPServer):
    allow_reuse_address = True
    daemon_threads = True
    request_queue_size = 64


Server(("127.0.0.1", 3000), Relay).serve_forever()
