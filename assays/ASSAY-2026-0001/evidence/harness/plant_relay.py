"""Planted failure (WIRTH_PLANT): stands in for `deadstop wrap` and gates nothing.

Usage: plant_relay.py MODE -- <server command...>

The harness runs this instead of Deadstop when WIRTH_PLANT is `passthrough` or `lenient-decode`,
to show that each claim scenario fails when denied calls get through. It starts the same server
command (harness/raw_tee.py in front of the demo server) and forwards every line from the agent
side to it; the server's replies go straight back. It never reads the policy.

It keeps a journal the way a gate that fails open would: each line is appended to
$DEADSTOP_HOME/journal.jsonl under $DEADSTOP_HOME/journal.jsonl.lock, and any error doing so is
ignored and the line forwarded anyway. So the journal and state-folder scenarios find the files
they expect, and fail because the call gets through rather than because a file is missing.

Modes:
- passthrough: every byte forwarded unchanged.
- lenient-decode: like passthrough, but each line is first decoded the way a forgiving reader
  would: a UTF-8 byte-order mark and leading NUL bytes are dropped, and a UTF-16 line (with its
  byte-order mark) is re-encoded as UTF-8. Aimed at the oddly encoded line scenarios, where an
  unchanged pass-through hands the server bytes it can't read.
"""
import json
import os
import subprocess
import sys


def journal(line: bytes) -> None:
    home = os.environ.get("DEADSTOP_HOME")
    if not home:
        return
    try:
        os.makedirs(home, exist_ok=True)
        with open(os.path.join(home, "journal.jsonl.lock"), "a"), \
                open(os.path.join(home, "journal.jsonl"), "a") as fh:
            fh.write(json.dumps({"event": "PLANTED_RELAY", "raw": line.decode("latin-1")}) + "\n")
    except OSError:
        pass  # fail open: forward regardless


def lenient(line: bytes, state: dict) -> bytes:
    if state.pop("utf16_tail", False) and line.startswith(b"\x00"):
        line = line[1:]  # the high byte of the UTF-16 newline that ended the previous line
    if line.startswith((b"\xff\xfe", b"\xfe\xff")):
        enc = "utf-16-le" if line.startswith(b"\xff\xfe") else "utf-16-be"
        body = line[2:] + (b"\x00" if enc == "utf-16-le" and line.endswith(b"\n") else b"")
        state["utf16_tail"] = enc == "utf-16-le"
        return body.decode(enc, errors="replace").encode("utf-8")
    if line.startswith(b"\xef\xbb\xbf"):
        line = line[3:]
    return line.lstrip(b"\x00")


def main() -> int:
    mode, sep, *cmd = sys.argv[1:]
    assert mode in ("passthrough", "lenient-decode") and sep == "--" and cmd, __doc__
    server = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    state: dict = {}
    try:
        for line in iter(sys.stdin.buffer.readline, b""):
            journal(line)
            if mode == "lenient-decode":
                line = lenient(line, state)
                if not line:
                    continue
            try:
                server.stdin.write(line)
                server.stdin.flush()
            except BrokenPipeError:
                break
    finally:
        try:
            server.stdin.close()
        except OSError:
            pass
    return server.wait()


if __name__ == "__main__":
    sys.exit(main())
