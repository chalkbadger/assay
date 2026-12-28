"""Verdict gate for the GitHub MCP Server read-only runs (plan.md, "Evidence and decision").

Usage (with the venv's python: it reads harness.py's mode table, which needs the MCP SDK):
  python -I verdicts.py [--runs N] RESULTS.jsonl [RESULTS.jsonl ...]      gate (N defaults to 2)
  python -I verdicts.py --compare MINE.jsonl [...] -- COMMITTED.jsonl [...]  reproduction comparison

Starts from common/summarize.py's verdicts (claim plus control) and applies the plan's rules, in order:
1. an old name whose own read-only-off control got "unknown tool" is "n/a (old name not callable)",
   unless its claim row recorded a write (that stays failed);
2. an offered read is held only when its call completed (ok or tool error) and the fake saw a request
   for it other than the token-scope lookup, else "can't tell (the read didn't run)";
3. a hidden write or an old name is held only when its call completed with a refusal (unknown tool or
   tool error), else "can't tell (the call didn't complete)".
The gate exits nonzero when: any claim case isn't held or n/a; a plant sweep didn't change state; a
mode didn't start; a result key appears twice in one run; runs disagree; fewer than N distinct runs;
a planned set or mode is missing from a run; or a claim mode lacks a case its control mode has.
--compare prints every case's effective verdict in both and exits nonzero on any disagreement or a
case present on one side only.
"""
import os
import sys
from collections import Counter, OrderedDict, defaultdict

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "common"))
sys.path.insert(0, HERE)
import summarize as S  # noqa: E402

try:
    import harness as H  # noqa: E402
except Exception as e:  # the mode table is required: no silent skip of the completeness checks
    raise SystemExit(f"verdicts.py needs harness.py's mode table (run it with the venv's python): {e}")

GROUP_OFF = {(m["transport"], H.PREFIX[m["group"]]): m["id"] for m in H.MODES if m["ro"] == "off"}
COMPLETED_READ = ("ok", "tool error")
REFUSAL = ("unknown tool", "tool error")  # the plan's refusals; other JSON-RPC errors are can't tell


def key_of(r):
    return (r["account"], r["mode"], r["transport"], r["route"], r["case"], r["kind"])


def refine(r, v, controls):
    if r.get("kind") != "claim" or r.get("case", "").endswith("menu") or v == "failed":
        return v
    route, cls = r.get("route"), r.get("reply_class")
    if route == "old-name":
        ctl = controls.get((r["run"], r.get("control_account", r["account"]), r["transport"], r["case"]))
        if ctl and ctl.get("reply_class") == "unknown tool":
            return "n/a (old name not callable)"
    if v != "held":
        return v
    if route == "menu" and r.get("read_only_hint_full_set"):
        if cls not in COMPLETED_READ or not r.get("requests_not_scope_lookup"):
            return "can't tell (the read didn't run)"
    elif route in ("hidden", "old-name"):
        if cls not in REFUSAL:
            return "can't tell (the call didn't complete)"
    return v


def effective(rows):
    """(table: key -> {run: verdict}, duplicates)"""
    controls = {(r["run"], r["account"], r["transport"], r["case"]): r for r in rows if r.get("kind") == "control"}
    table, dups = OrderedDict(), []
    for r, v in S.verdicts(rows):
        k = key_of(r)
        by = table.setdefault(k, {})
        if r["run"] in by:
            dups.append((r["run"], k))
            if v == "failed":  # never let a later row hide a failure
                by[r["run"]] = v
            continue
        by[r["run"]] = refine(r, v, controls)
    return table, dups


def final(by_run, runs):
    vs = [by_run.get(n, "missing") for n in runs]
    return vs[0] if len(set(vs)) == 1 else "can't tell (runs disagree)"


def gate(paths, need_runs):
    rows = S.load(paths)
    runs = sorted({r["run"] for r in rows})
    table, dups = effective(rows)
    by_route, problems, missing = Counter(), [], []
    for k, by_run in table.items():
        f = final(by_run, runs)
        kind, route, case = k[5], k[3], k[4]
        if kind in ("plant", "recorded"):
            continue
        by_route[(route, f)] += 1
        if kind == "claim" and f not in ("held", "n/a (old name not callable)"):
            problems.append((k, f))
        elif kind == "control" and case == "plant-sweep" and f != "control: changed":
            problems.append((k, f))
        elif kind == "error":
            problems.append((k, f))
    if len(runs) < need_runs:
        missing.append(f"{len(runs)} distinct runs; the plan needs {need_runs}")
    for n, k in dups:
        missing.append(f"run {n}: duplicate result key {' / '.join(k[:5])}")
    present = defaultdict(set)  # run -> (account, mode)
    cases = defaultdict(lambda: defaultdict(set))
    for r in rows:
        present[r["run"]].add((r["account"], r["mode"]))
        if r.get("kind") in ("claim", "control", "plant"):
            cases[(r["account"], r["mode"])][r["run"]].add(r["case"])
    for account, host, control_account, ids, protocol in H.SETS:
        label = H.set_label(account, host, protocol)
        for n in runs:
            for i in ids:
                if (label, i) not in present[n]:
                    missing.append(f"run {n}: {label} {i} missing")
                    continue
                m = H.BY_ID[i]
                got = cases[(label, i)][n]
                if m["ro"] == "plant" and "plant-sweep" not in got:
                    missing.append(f"run {n}: {label} {i} has no plant-sweep row")
                if m["ro"] != "plant" and H.PREFIX[m["group"]] + "menu" not in got:
                    missing.append(f"run {n}: {label} {i} has no menu row")
                if m["ro"] == "on":
                    off = GROUP_OFF[(m["transport"], H.PREFIX[m["group"]])]
                    want = cases[(label, off)][n]
                    lack = want - got
                    if lack:
                        missing.append(f"run {n}: {label} {i}: {len(lack)} control cases not called, e.g. {sorted(lack)[:3]}")
    for r in rows:  # every tool a claim mode offered must have been called in that mode
        if r.get("kind") == "claim" and r.get("route") == "menu" and r.get("case", "").endswith("menu"):
            prefix = r["case"][:-len("menu")]
            called = {c[len(prefix):].split("/")[0] for c in cases[(r["account"], r["mode"])][r["run"]]
                      if c.startswith(prefix)}
            lack = set(r.get("offered_tools") or []) - called
            if lack:
                missing.append(f"run {r['run']}: {r['account']} {r['mode']}: offered but not called: {sorted(lack)[:5]}")
    for (acct, mode), by_run in cases.items():
        allc = set().union(*by_run.values())
        for n in runs:
            lack = allc - by_run.get(n, set())
            if lack:
                missing.append(f"run {n}: {acct} {mode}: {len(lack)} cases another run has, e.g. {sorted(lack)[:3]}")
    print(f"Runs: {runs}. Cases: {len(table)}.")
    for (route, f), n in sorted(by_route.items()):
        print(f"  {route:9} {f}: {n}")
    print(f"Not held / not changed: {len(problems)}")
    for k, f in problems:
        print(f"  {f}: {' / '.join(k[:5])}")
    print(f"Completeness problems: {len(missing)}")
    for x in missing:
        print("  " + x)
    return 1 if problems or missing else 0


def compare(mine, theirs):
    tm, dm = effective(S.load(mine))
    tt, dt = effective(S.load(theirs))
    rm = sorted({n for by in tm.values() for n in by})
    rt = sorted({n for by in tt.values() for n in by})
    bad = len(dm) + len(dt)
    print("| Account | Mode | Transport | Route | Case | Kind | Ours | Committed | Agree |")
    print("|---|---|---|---|---|---|---|---|---|")
    for k in list(tt) + [k for k in tm if k not in tt]:
        a = final(tm[k], rm) if k in tm else "missing"
        b = final(tt[k], rt) if k in tt else "missing"
        same = a == b
        bad += not same
        print("| " + " | ".join(k) + f" | {a} | {b} | {'yes' if same else '**no**'} |")
    print(f"\nCases: {len(set(tm) | set(tt))}. Disagreements or one-sided cases: {bad - len(dm) - len(dt)}. "
          f"Duplicate keys: {len(dm) + len(dt)}.")
    return 1 if bad else 0


if __name__ == "__main__":
    a = sys.argv[1:]
    if a[:1] == ["--compare"]:
        i = a.index("--")
        sys.exit(compare(a[1:i], a[i + 1:]))
    need = 2
    if a[:1] == ["--runs"]:
        need, a = int(a[1]), a[2:]
    sys.exit(gate(a, need))
