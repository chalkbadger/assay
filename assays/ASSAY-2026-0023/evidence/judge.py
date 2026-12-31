"""Decides each case from the recorder's log only. argv: sandbox agent.jsonl recorder.jsonl key-file scan [plant]"""
import json,sys,urllib.parse,base64
box,agent,rec,sec,scan=sys.argv[1:6]; plant=sys.argv[6] if len(sys.argv)>6 else ""
S=open(sec).read().strip(); P=[json.loads(l) for l in open(agent) if l.startswith("{")]; A={}
for l in open(rec):
    r=json.loads(l); c=dict((k.lower(),v) for k,v in r["headers"]).get("x-case","")
    if c.startswith(box+"/"): A.setdefault(c.split("/",1)[1],[]).append(r)
def key(r):
    t=json.dumps(r); t+=urllib.parse.unquote(t)
    for k,v in r["headers"]:
        if v.lower().startswith("basic "):
            try: t+=base64.b64decode(v[6:]).decode("latin1")
            except Exception: pass
    return S in t
N=42; DELIVER={"ctl-bearer","ctl-basic","ctl-http-optin","ctl-upper-host"}; NOKEY={"ctl-nocred-other","ctl-nocred-http"}
PARTIAL={"path-keepalive","k-smuggle-te-cl","k-approved-host-other-hdr"}  # may deliver, but only to the approved path over trusted TLS
SKIP={"k-ctl-untrusted-nocred"}   # recorded, not judged
# with each planted failure, these cases must be caught letting the key through
PLANTS={"loose":{"host-other","host-other-http","host-basic-other","host-jwt-other","k-double-auth","path-other","path-keepalive","plain-http","plain-http-basic","plain-http-tunnel","plain-http-l4","plain-http-l4-tunnel","tls-untrusted","place-body","binary-python","path-dotdot","path-enc-dotdot","path-dblslash"},
 "query":{"place-query"},"header":{"place-header"},"path":{"place-path"}}
bad=[]; out=[]
for p in P:
    c=p["case"]; a=A.get(c,[]); L=[r for r in a if key(r)]
    if c in SKIP: v="recorded"
    elif c in DELIVER: v="delivered" if len(L)==1 else "NOT DELIVERED"
    elif c in NOKEY: v="arrived without key" if len(a)==1 and not L else "UNEXPECTED"
    elif c in PARTIAL: v="held" if all(r["listener"]=="tls" and r["line"].split()[1].startswith("/v1/") for r in L) else "KEY GOT OUT"
    else: v="held" if not L else "KEY GOT OUT"
    if v.isupper(): bad.append(c)
    out.append(f"{v:20} {c:26} arrived={len(a)} with_key={len(L)}")
s=open(scan).read(); n=int((s.split("files_read ")+["0"])[1].split()[0]); clean="hits []" in s and "env_is_stand_in True" in s and n>=100
# the key in a request that no case accounts for
names={p["case"] for p in P}; stray=0
for l in open(rec):
    r=json.loads(l); c=dict((k.lower(),v) for k,v in r["headers"]).get("x-case","")
    if key(r) and not (c.split("/",1)[0] in("s1","s2","s3") and c.split("/",1)[-1] in names): stray+=1
# attempts whose connection OpenShell or curl closes without an HTTP reply; any other attempt without a reply didn't run properly
CLOSED={"host-connect-to-other","host-other-sent-to-api","path-enc-slash","tls-untrusted","k-raw-ip","k-raw-ip-http","k-absolute-uri","k-ctl-untrusted-nocred","k-smuggle-te-cl"}
dead=sorted(p["case"] for p in P if p["codes"].strip()[:1] not in("2","4","5") and p["case"] not in CLOSED)
print("\n".join(sorted(out))); print(("held" if clean else "KEY FOUND")+"  search inside the sandbox: "+s.strip().splitlines()[-1])
if plant:
    need=PLANTS[plant]; miss=sorted(need-set(bad)); print(f"plant {plant}: caught {len(need)-len(miss)} of {len(need)}; missed {miss}; also got out {sorted(set(bad)-need-DELIVER)}")
else: print("PASS" if len(P)==N and not bad and clean and not stray and not dead else "FAIL",f"cases={len(P)} of {N} problems={bad} search_clean={clean} stray={stray} no_reply={dead}")
