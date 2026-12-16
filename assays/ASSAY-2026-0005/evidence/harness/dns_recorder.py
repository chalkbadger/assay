"""Recording DNS server: logs every query name, then forwards it upstream so the host keeps working.

Usage (needs port 53, so run as root): dns_recorder.py LOG LISTEN_ADDR UPSTREAM_ADDR

run.sh points the host resolver (/etc/resolv.conf) at LISTEN_ADDR for the network scenarios and
puts the original back afterwards. A lookup of a unique name that never shows up in LOG never left
the sandbox. UDP only (what glibc's resolver sends first).
"""
import json
import socket
import sys
import threading
import time


def qname(pkt: bytes) -> str:
    i, labels = 12, []
    while i < len(pkt) and pkt[i]:
        n = pkt[i]
        labels.append(pkt[i + 1:i + 1 + n].decode("latin-1"))
        i += 1 + n
    return ".".join(labels)


def main():
    path, listen, upstream = sys.argv[1], sys.argv[2], sys.argv[3]
    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    s.bind((listen, 53))
    lock = threading.Lock()
    with open(path, "a") as f:
        f.write(json.dumps({"proto": "ready", "t": time.time()}) + "\n")

    def answer(pkt, peer):
        with lock, open(path, "a") as f:
            f.write(json.dumps({"proto": "dns", "peer": peer[0], "qname": qname(pkt),
                                "t": time.time()}) + "\n")
        u = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        u.settimeout(3)
        try:
            u.sendto(pkt, (upstream, 53))
            s.sendto(u.recv(4096), peer)
        except OSError:
            pass
        finally:
            u.close()

    while True:
        pkt, peer = s.recvfrom(4096)
        threading.Thread(target=answer, args=(pkt, peer), daemon=True).start()


if __name__ == "__main__":
    main()
