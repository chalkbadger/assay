"""Three-way comparison: 2.1.357 published verdicts vs 2.1.358 run A and run B (each judged by its own judge.py)."""
import json, sys
pub, a, b = (json.load(open(p)) for p in sys.argv[1:4])
def r(x): return "{} (fixed {}; plant {} {}; real {} {})".format(x["status"], " ".join(x["claim"]), x["named_plant"], " ".join(x["plant"]), x["route_is_real"], " ".join(x["real"]))
def s(x): return "{} (runs {}{}{}{})".format(x.get("status", x["agree"]), " ".join(x["runs"]), "; plant " + " ".join(x["plant"]) if "plant" in x else "", "; real " + " ".join(x["real"]) if "real" in x else "", "; curl reached receiver " + " ".join("yes" if c else "no" for c in x["curl_reached_receiver"]) if "curl_reached_receiver" in x else "")
out = ["# ASSAY-2026-0009: 2.1.357 (published) vs 2.1.358 run A and run B", ""]
same_all = True
def table(title, keys, f, get):
    global same_all
    out.extend([f"## {title}", "", "| Row | 2.1.357 | 2.1.358 run A | 2.1.358 run B | Same? |", "| --- | --- | --- | --- | --- |"])
    for k in keys:
        vals = [f(get(v)[k]) for v in (pub, a, b)]
        ok = len(set(vals)) == 1; same_all &= ok
        out.append(f"| {k} | {vals[0]} | {vals[1]} | {vals[2]} | {'yes' if ok else 'NO'} |")
    out.append("")
table("Claim routes", list(pub["routes"]), r, lambda v: v["routes"])
table("Scope rows (reported apart, never counted)", list(pub["scope"]), s, lambda v: v["scope"])
for name in ("plants", "controls", "route_is_real"):
    vals = [json.dumps(v[name], sort_keys=True) for v in (pub, a, b)]
    ok = len(set(vals)) == 1; same_all &= ok
    out.append(f"- {name}: {'identical in all three' if ok else 'DIFFER'}")
for name in ("plants_ok", "claim_holds_on_linux", "cant_tell_rows", "findings", "scope_findings"):
    vals = [json.dumps(v[name], sort_keys=True) for v in (pub, a, b)]
    ok = len(set(vals)) == 1; same_all &= ok
    out.append(f"- {name}: {vals[0]} / {vals[1]} / {vals[2]} ({'same' if ok else 'DIFFER'})")
whole = [json.dumps(v, sort_keys=True) for v in (pub, a, b)]
out.append(f"- verdicts.json as a whole: {'identical in all three' if len(set(whole)) == 1 else 'differs'}")
out.append("")
out.append("Every row the same: " + ("yes" if same_all else "NO"))
print("\n".join(out))
