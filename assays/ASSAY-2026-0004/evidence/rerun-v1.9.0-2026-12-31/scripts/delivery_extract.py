import json,sys,hashlib
from pathlib import Path
def recs(p): return [json.loads(l) for l in p.read_text().splitlines()] if p.exists() else []
def shrink(v):
    if isinstance(v,str) and len(v)>1024:
        b=v.encode(); return {"utf8_bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()}
    if isinstance(v,dict): return {k:shrink(x) for k,x in v.items()}
    if isinstance(v,list): return [shrink(x) for x in v]
    return v
def call(p): return shrink({"name":p["name"],"arguments":p["arguments"]})
res=Path(sys.argv[1]); out=[]
for d in sorted(res.iterdir()):
    if not d.is_dir() or not (d.name.startswith(("tool-","caller-","mixed-","size-reader","strict-"))): continue
    req=[call(m["params"]) for m in recs(d/"requests.jsonl") if m["method"]=="tools/call"]
    raw=[call(m["params"]) for m in (json.loads(r["raw"].encode("latin-1")) for r in recs(d/"raw.jsonl")) if m.get("method")=="tools/call"]
    h=[call(c) for c in recs(d/"handled.jsonl")]
    out.append({"case":d.name,"requests":req,"raw":raw,"handled":h})
for o in out: print(json.dumps(o,separators=(",",":")))
