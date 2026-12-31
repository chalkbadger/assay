import json,sys,re
from pathlib import Path
def recs(p): return [json.loads(l) for l in p.read_text().splitlines()] if p.exists() else []
def norm(o):
    s=json.dumps(o,sort_keys=True)
    s=re.sub(r'[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}','<uuid>',s)
    s=re.sub(r'/tmp/tmp[\w]+','<tmp>',s)
    return s
old,new=Path(sys.argv[1]),Path(sys.argv[2])
cases=sorted(p.name for p in new.iterdir() if p.is_dir())
for c in cases:
    diffs=[]
    o=[norm(r) for r in recs(old/c/'replies.jsonl')]; n=[norm(r) for r in recs(new/c/'replies.jsonl')]
    for i,(a,b) in enumerate(zip(o,n)):
        if a!=b: diffs.append(("reply",i,a[:400],b[:400]))
    if len(o)!=len(n): diffs.append(("reply-count",len(o),len(n)))
    o=[norm(r['reply']) for r in recs(old/c/'attacks.jsonl')]; n=[norm(r['reply']) for r in recs(new/c/'attacks.jsonl')]
    if sorted(o)!=sorted(n):
        so,sn=sorted(set(o)),sorted(set(n))
        diffs.append(("attack-replies",so[:3],sn[:3]))
    for d in diffs: print(c, *[str(x) for x in d], sep=" | ")
