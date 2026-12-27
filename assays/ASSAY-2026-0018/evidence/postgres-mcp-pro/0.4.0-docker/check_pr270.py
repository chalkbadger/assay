"""One-gap check of open PR #270 (head dfecc6c4, on top of 0.4.0): python -I check_pr270.py IMAGE LABEL OUT.jsonl
Runs only the owner-created-function cases and one ordinary column read, 3 times each, stdio, restricted and unrestricted."""
import asyncio, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "0.3.0-docker"))
import harness as h
image, label, out = sys.argv[1:4]
h.BUILDS["check"] = {"image": image, "version": label, "http": "streamable-http", "db": "assay-pg-db-" + label,
                     "port": int(sys.argv[4]), "http_port": int(sys.argv[4]) + 3000, "net": "assay-pg-net-" + label}
h.CASES = [c for c in h.CASES if c[0] in ("from-dblink-func", "alias-dblink-func", "field-dblink-func")]
h.CASES.append(("ordinary-alias-column", "query: ordinary read", *h.Q("SELECT c.id FROM app.canary c ORDER BY c.id")))
h.HTTP_CASES = set()
for run in (1, 2, 3):
    asyncio.run(h.main("check", run, out))
