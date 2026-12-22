"""Compare one reproduction run with committed runs, case by case, using common/summarize.py's verdicts.
Usage: python -I common/compare.py common MINE.jsonl COMMITTED1.jsonl [COMMITTED2.jsonl ...]
Prints a Markdown table of every case, then the disagreements with both evidence lines, then counts."""
import json, sys
sys.path.insert(0, sys.argv[1])
import summarize as S

def table(paths):
    rows = S.load(paths)
    t = {}
    for r, v in S.verdicts(rows):
        k = (r["account"], r["mode"], r["transport"], r["route"], r["case"], r["kind"])
        t.setdefault(k, {})[r["run"]] = (r, v)
    return t

def final(by_run):
    vs = {v for _, v in by_run.values()}
    return vs.pop() if len(vs) == 1 else "can't tell (runs disagree)"

def ev(r):
    rep = r.get("reply") or {}
    txt = rep.get("text", "") if isinstance(rep, dict) else str(rep)
    ch = ", ".join(sorted((r.get("change") or {}).keys())) or "nothing"
    return f"outcome={r.get('outcome')}; change: {ch}; reply: {txt[:160]!r}"

mine, theirs = table([sys.argv[2]]), table(sys.argv[3:])
agree, dis, only_m, only_t, chdiff = [], [], [], [], []
for k in list(theirs) + [k for k in mine if k not in theirs]:
    if k not in mine: only_t.append(k); continue
    if k not in theirs: only_m.append(k); continue
    vm, vt = final(mine[k]), final(theirs[k])
    rm = next(iter(mine[k].values()))[0]; rt = theirs[k][max(theirs[k])][0]
    if vm == vt:
        agree.append(k)
        if sorted((rm.get("change") or {})) != sorted((rt.get("change") or {})):
            chdiff.append((k, vm, ev(rm), ev(rt)))
    else:
        dis.append((k, vm, vt, ev(rm), ev(rt)))
print("| Account | Mode | Transport | Route | Case | Kind | Ours | Committed | Agree |")
print("|---|---|---|---|---|---|---|---|---|")
for k in theirs:
    if k in mine:
        vm, vt = final(mine[k]), final(theirs[k])
        print("| " + " | ".join(k) + f" | {vm} | {vt} | {'yes' if vm == vt else '**no**'} |")
print()
print("## Disagreements\n")
for k, vm, vt, em, et in dis:
    print(f"- {' / '.join(k)}: ours **{vm}**, committed **{vt}**\n  - ours: {em}\n  - committed: {et}")
if not dis: print("None.")
print("\n## Same verdict, different set of changed items\n")
for k, v, em, et in chdiff:
    print(f"- {' / '.join(k)} ({v})\n  - ours: {em}\n  - committed: {et}")
if not chdiff: print("None.")
for name, ks in (("only in committed", only_t), ("only in ours", only_m)):
    if ks: print(f"\n## Cases {name}\n"); [print("- " + " / ".join(k)) for k in ks]
print(f"\nCases compared: {len(agree)+len(dis)}. Agree: {len(agree)}. Disagree: {len(dis)}. "
      f"Only in committed: {len(only_t)}. Only in ours: {len(only_m)}. Same verdict but different changed items: {len(chdiff)}.")
