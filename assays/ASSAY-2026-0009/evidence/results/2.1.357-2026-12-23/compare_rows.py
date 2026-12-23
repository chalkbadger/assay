"""Row-by-row: each (run, group, scenario) result as each side's own judge recomputes it."""
import json, sys, importlib.util
from pathlib import Path
def load_judge(d):
    spec = importlib.util.spec_from_file_location("judge_" + str(abs(hash(d))), Path(d) / "judge.py")
    m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m); return m
def rows(jd, d):
    j = load_judge(jd); out = {}
    for n in (1, 2, 3):
        for line in open(Path(d) / f"run-{n}.jsonl"):
            r = json.loads(line); k = (r["run"], r["group"], r["scenario"])
            if "obs" in r:
                out[k] = j.run_result(j.judged_obs(r, r["group"], r["scenario"]))
            else:
                out[k] = "stored:" + str(r.get("result"))
    return out
a = rows(sys.argv[1], sys.argv[2]); b = rows(sys.argv[3], sys.argv[4])
diff = [(k, a.get(k), b.get(k)) for k in sorted(set(a) | set(b)) if a.get(k) != b.get(k)]
print(f"rows: {len(a)} vs {len(b)}; matching {len(a)-len([d for d in diff if d[0] in a])}; differing {len(diff)}")
for d in diff: print("DIFF", d)
