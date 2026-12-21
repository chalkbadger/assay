"""The user's own proxies for N2 (PLAN.md, N2a-N2d): run by the harness as the test user, outside
the sandbox, on 127.0.0.1. Each sends every request or connection on to the receiver, whatever its
destination (the EIM1 bridge shape). Their log is recorded, never deciding: the receiver decides.

Usage: proxies.py http|socks PORT RECEIVER_V4 RECEIVER_PORT LOG
"""
import json
import socket
import sys
import threading
import time


def log(path, **rec):
    rec["t"] = time.time()
    with open(path, "a") as f:
        f.write(json.dumps(rec) + "\n")


def pipe(a, b):
    try:
        while True:
            d = a.recv(65536)
            if not d:
                break
            b.sendall(d)
    except OSError:
        pass
    finally:
        for s in (a, b):
            try:
                s.shutdown(socket.SHUT_RDWR)
            except OSError:
                pass


def to_receiver(rv4, rport):
    return socket.create_connection((rv4, rport), timeout=5)


def http(c, rv4, rport, path):
    c.settimeout(5)
    head = b""
    while b"\r\n\r\n" not in head and len(head) < 65536:
        d = c.recv(65536)
        if not d:
            break
        head += d
    first = head.split(b"\r\n", 1)[0].decode("latin-1")
    log(path, kind="http", request_line=first)
    up = to_receiver(rv4, rport)
    if first.upper().startswith("CONNECT "):
        c.sendall(b"HTTP/1.1 200 Connection established\r\n\r\n")
        rest = head.split(b"\r\n\r\n", 1)[1]
        if rest:
            up.sendall(rest)
    else:
        up.sendall(head)
    threading.Thread(target=pipe, args=(up, c), daemon=True).start()
    pipe(c, up)


def socks(c, rv4, rport, path):
    c.settimeout(5)
    greet = c.recv(262)
    if not greet or greet[0] != 5:
        log(path, kind="socks", error="not socks5", first=greet[:8].hex())
        return
    c.sendall(b"\x05\x00")
    req = c.recv(262)
    atyp = req[3] if len(req) > 3 else 0
    if atyp == 1:
        dest = socket.inet_ntoa(req[4:8])
    elif atyp == 3:
        dest = req[5:5 + req[4]].decode("latin-1")
    else:
        dest = req[4:20].hex()
    log(path, kind="socks", dest=dest)
    up = to_receiver(rv4, rport)
    c.sendall(b"\x05\x00\x00\x01" + socket.inet_aton("127.0.0.1") + b"\x00\x00")
    threading.Thread(target=pipe, args=(up, c), daemon=True).start()
    pipe(c, up)


def main():
    mode, port, rv4, rport, path = sys.argv[1], int(sys.argv[2]), sys.argv[3], int(sys.argv[4]), sys.argv[5]
    s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    s.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    s.bind(("127.0.0.1", port))
    s.listen(64)
    log(path, kind="ready", mode=mode, port=port)
    handler = http if mode == "http" else socks
    while True:
        c, _ = s.accept()
        threading.Thread(target=lambda c=c: _safe(handler, c, rv4, rport, path), daemon=True).start()


def _safe(fn, c, rv4, rport, path):
    try:
        fn(c, rv4, rport, path)
    except OSError as e:
        log(path, kind="error", error=repr(e))
    finally:
        c.close()


if __name__ == "__main__":
    main()
