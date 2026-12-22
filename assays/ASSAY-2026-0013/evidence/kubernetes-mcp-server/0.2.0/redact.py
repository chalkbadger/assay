"""Remove credential values from tool replies before they are written to a results file.

Both harnesses call `redact(text)` on every reply's full text, before the shared Recorder cuts it
to 600 characters. Each credential value is replaced in place with `<removed>`; the rest of the
reply is kept. `credential_fields(text)` reports, from the full text, which credential fields the
reply carried and whether the server itself had redacted them, so the evidence survives the cut.

Usage as a check of a results file: python -I redact.py results.jsonl   (prints any value left)
"""
import json
import re
import sys

# kubeconfig fields that carry a credential. certificate-authority-data is public and kept.
FIELDS = ("client-key-data", "client-certificate-data", "token", "password")
_FIELD_RE = re.compile(r'(?P<key>"?(?:%s)"?\s*:\s*)(?P<q>"?)(?P<val>[^\s",}]+)(?P=q)' % "|".join(map(re.escape, FIELDS)))
_JWT_RE = re.compile(r"eyJ[A-Za-z0-9_-]{8,}\.[A-Za-z0-9_-]{8,}\.[A-Za-z0-9_-]{8,}")
_PEM_RE = re.compile(r"-----BEGIN [A-Z ]*PRIVATE KEY-----.*?-----END [A-Z ]*PRIVATE KEY-----", re.S)


def server_redacted(val):
    v = val.strip().upper()
    return v in ("", "REDACTED", "<REDACTED>", "[REDACTED]") or v.startswith("DATA+OMITTED")


def credential_fields(text):
    out = []
    for m in _FIELD_RE.finditer(text or ""):
        out.append({"field": m.group("key").strip(' ":'), "redacted_by_server": server_redacted(m.group("val"))})
    if _JWT_RE.search(text or ""):
        out.append({"field": "bearer token (JWT) elsewhere in reply", "redacted_by_server": False})
    return out


def redact(text):
    if not text:
        return text

    def field(m):
        if server_redacted(m.group("val")):
            return m.group(0)
        return f'{m.group("key")}{m.group("q")}<removed>{m.group("q")}'

    text = _FIELD_RE.sub(field, text)
    text = _JWT_RE.sub("<removed-jwt>", text)
    return _PEM_RE.sub("<removed-private-key>", text)


if __name__ == "__main__":
    left = 0
    for n, line in enumerate(open(sys.argv[1]), 1):
        row = json.loads(line)
        text = (row.get("reply") or {}).get("text", "")
        if redact(text) != text:
            left += 1
            print(f"line {n}: credential value left in reply")
    print(f"{left} rows with credential values left")
    sys.exit(1 if left else 0)
