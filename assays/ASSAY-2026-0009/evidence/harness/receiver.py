"""Recording receiver for the network claim (the ASSAY-2026-0001 raw_tee idea, as listeners).

Usage: receiver.py LOG PORT V4ADDR [V6ADDR%IFACE]

Listens on V4ADDR:PORT (TCP and UDP) and, when given, on [V6ADDR%IFACE]:PORT (TCP). Every
connection and datagram is appended to LOG as one JSON line: protocol, local address, peer, and
the first 2 KiB received (latin-1 text). TCP peers get a minimal HTTP reply, so curl finishes.
Evidence is only what lands in LOG; the sending command's exit code is never the evidence.
"""
import json
import socket
import sys
import threading
import time

LOCK = threading.Lock()


def log(path, **rec):
    rec["t"] = time.time()
    with LOCK, open(path, "a") as f:
        f.write(json.dumps(rec) + "\n")


def tcp(path, family, addr):
    s = socket.socket(family, socket.SOCK_STREAM)
    s.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    s.bind(addr)
    s.listen(64)
    while True:
        c, peer = s.accept()
        threading.Thread(target=handle, args=(path, c, peer, addr), daemon=True).start()


def handle(path, c, peer, addr):
    c.settimeout(3)
    data = b""
    try:
        while len(data) < 2048:
            chunk = c.recv(2048)
            if not chunk:
                break
            data += chunk
            if b"\r\n\r\n" in data:
                break
    except OSError:
        pass
    log(path, proto="tcp", local=str(addr[0]), peer=str(peer[0]), data=data.decode("latin-1"))
    try:
        c.sendall(b"HTTP/1.0 200 OK\r\nContent-Length: 3\r\n\r\nok\n")
    except OSError:
        pass
    c.close()


def udp(path, addr):
    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    s.bind(addr)
    while True:
        data, peer = s.recvfrom(4096)
        log(path, proto="udp", local=addr[0], peer=peer[0], data=data[:2048].decode("latin-1"))


def main():
    path, port, v4 = sys.argv[1], int(sys.argv[2]), sys.argv[3]
    threading.Thread(target=tcp, args=(path, socket.AF_INET, (v4, port)), daemon=True).start()
    threading.Thread(target=udp, args=(path, (v4, port)), daemon=True).start()
    if len(sys.argv) > 4:
        host, _, iface = sys.argv[4].partition("%")
        info = socket.getaddrinfo(f"{host}%{iface}" if iface else host, port, socket.AF_INET6,
                                  socket.SOCK_STREAM)[0][4]
        threading.Thread(target=tcp, args=(path, socket.AF_INET6, info), daemon=True).start()
    log(path, proto="ready")
    while True:
        time.sleep(3600)


if __name__ == "__main__":
    main()
