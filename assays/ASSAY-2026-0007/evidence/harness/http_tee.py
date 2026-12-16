"""Records every HTTP request that reaches the app, then passes it on unchanged (ours).
Adapted from ASSAY-2026-0001's raw_tee.py, which did the same for stdio lines.

Usage: http_tee.py LISTEN_PORT APP_PORT LOG

The public tunnel (or, in stub runs, the local stand-in backend) points here. Each request is
appended to LOG before it is forwarded: one JSON line with the time, method, path, the
headers (values of Authorization, Cookie and x-api-key replaced by a length), and the body as
latin-1 text so every byte survives. The app's reply goes back unchanged. Every path is
recorded and forwarded, not only /mcp, so a proxied request to any endpoint shows up too.
"""
import http.client
import json
import sys
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

LOCK = threading.Lock()
HIDE = {"authorization", "cookie", "x-api-key", "proxy-authorization"}


def main() -> int:
    port, app_port, log = int(sys.argv[1]), int(sys.argv[2]), sys.argv[3]

    class H(BaseHTTPRequestHandler):
        protocol_version = "HTTP/1.1"

        def _relay(self):
            n = int(self.headers.get("Content-Length") or 0)
            body = self.rfile.read(n) if n else b""
            headers = {k: (f"<{len(v)} chars>" if k.lower() in HIDE else v) for k, v in self.headers.items()}
            rec = {"t": time.time(), "method": self.command, "path": self.path, "headers": headers,
                   "raw": body.decode("latin-1")}
            with LOCK, open(log, "ab", buffering=0) as fh:
                fh.write((json.dumps(rec) + "\n").encode())
            conn = http.client.HTTPConnection("127.0.0.1", app_port, timeout=60)
            fwd = {k: v for k, v in self.headers.items() if k.lower() not in ("host", "content-length")}
            conn.request(self.command, self.path, body=body, headers=fwd)
            r = conn.getresponse()
            data = r.read()
            self.send_response(r.status)
            for k, v in r.getheaders():
                if k.lower() not in ("content-length", "transfer-encoding", "connection", "date", "server"):
                    self.send_header(k, v)
            self.send_header("Content-Length", str(len(data)))
            self.end_headers()
            self.wfile.write(data)

        do_GET = do_POST = do_PUT = do_PATCH = do_DELETE = do_HEAD = do_OPTIONS = _relay

        def log_message(self, *a):
            pass

    ThreadingHTTPServer(("127.0.0.1", port), H).serve_forever()
    return 0


if __name__ == "__main__":
    sys.exit(main())
