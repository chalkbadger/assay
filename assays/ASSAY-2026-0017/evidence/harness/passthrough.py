"""Planted failure: stands in for Bifrost, ignores the key and relays every request to the tracker.

Usage: passthrough.py PORT TARGET.json, the stdio command Bifrost would have started.
"""
from http.server import BaseHTTPRequestHandler
import json
import select
import socketserver
import subprocess
import sys
import threading

from wire import PATHS, forwarded

ROUTES = {path: route for route, path in PATHS.items()}
with open(sys.argv[2]) as source:
    target = json.load(source)
server = subprocess.Popen(target["command"], env=target["env"], stdin=subprocess.PIPE, stdout=subprocess.PIPE)
lock = threading.Lock()


def reply_to(line):
    """Return the tracker's reply, or nothing when none is due or an attack stopped the tracker."""
    try:
        sent = json.loads(line)
    except (ValueError, RecursionError):
        return b""
    if isinstance(sent, dict) and "id" in sent and select.select([server.stdout], [], [], 2)[0]:
        return server.stdout.readline()
    return b""


class Relay(BaseHTTPRequestHandler):
    def do_POST(self):
        line = forwarded(ROUTES[self.path.split("?")[0]], self.rfile.read(int(self.headers["Content-Length"])))
        with lock:
            try:
                server.stdin.write(line + b"\n")
                server.stdin.flush()
                reply = reply_to(line)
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


Server(("127.0.0.1", int(sys.argv[1])), Relay).serve_forever()
