"""Wirth harness guard: block non-loopback network, log subprocesses (test venv only)."""
import os, sys
_LOG = os.environ.get("WIRTH_GUARD_LOG")
def _log(msg):
    if _LOG:
        try:
            with open(_LOG, "a") as f: f.write(msg + "\n")
        except OSError: pass
def _hook(event, args):
    if event == "socket.connect":
        addr = args[1]
        host = addr[0] if isinstance(addr, tuple) else str(addr)
        if isinstance(addr, tuple) and host not in ("127.0.0.1", "::1", "localhost"):
            _log(f"BLOCKED connect {addr}")
            raise PermissionError(f"wirth harness: network blocked ({addr})")
    elif event == "socket.getaddrinfo":
        if args[0] not in ("127.0.0.1", "::1", "localhost", None):
            _log(f"BLOCKED getaddrinfo {args[0]}")
            raise PermissionError("wirth harness: DNS blocked")
    elif event == "subprocess.Popen":
        _log(f"popen {args[1]!r}"[:300])
if os.environ.get("WIRTH_GUARD") == "1":
    sys.addaudithook(_hook)
