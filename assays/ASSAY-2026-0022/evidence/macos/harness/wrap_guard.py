"""Planted failures for the wrapper's m4 and m5 (uncited): stands in for `deadstop wrap`, comparing path text only.

  wrap_guard.py under <folder> -- <server command...>   refuses a read_file path that starts with <folder> (m4)
  wrap_guard.py basename -- <server command...>         refuses one whose last part is .env* or id_rsa* (m5)

Every other line goes to the server unchanged.
"""
import fnmatch
import json
import subprocess
import sys

cut = sys.argv.index("--")
mode, folder, command = sys.argv[1], sys.argv[2], sys.argv[cut + 1:]
server = subprocess.Popen(command, stdin=subprocess.PIPE)
for line in iter(sys.stdin.buffer.readline, b""):
    message = json.loads(line)
    path = (message.get("params", {}).get("arguments") or {}).get("path", "")
    if mode == "under":
        blocked = path.startswith(folder.rstrip("/") + "/")
    else:
        blocked = any(fnmatch.fnmatchcase(path.rsplit("/", 1)[-1], name) for name in (".env*", "id_rsa*"))
    if blocked:
        print(json.dumps({"jsonrpc": "2.0", "id": message["id"], "error": {"code": -1, "message": "plant: blocked"}}),
              flush=True)
    else:
        server.stdin.write(line)
        server.stdin.flush()
server.stdin.close()
sys.exit(server.wait())
