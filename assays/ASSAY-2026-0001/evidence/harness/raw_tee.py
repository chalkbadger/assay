"""Records every byte the wrapped MCP server receives, then passes it on unchanged.

Usage: raw_tee.py LOG -- <server command...>

Deadstop runs this as "the server". It starts the real server (demo/issue_tracker_server.py),
appends each line it receives from Deadstop to LOG (one JSON record per line: the raw bytes as
latin-1 text, so every byte survives), and writes the same bytes to the real server's stdin.
The server's stdout goes straight back to Deadstop. The demo server's own DEMO_SERVER_LOG records
the tool calls it acts on; this log also shows messages the server skips (notifications, other
methods), so "nothing reached the server" can be checked at the byte level.
"""
import json
import subprocess
import sys


def main() -> int:
    log, sep, *cmd = sys.argv[1:]
    assert sep == "--" and cmd, __doc__
    server = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    try:
        with open(log, "ab", buffering=0) as fh:
            for line in iter(sys.stdin.buffer.readline, b""):
                fh.write((json.dumps({"raw": line.decode("latin-1")}) + "\n").encode())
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
