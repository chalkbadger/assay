"""Summarize one or more results files: a verdict per case, derived from claim + control.

Usage: python -I summarize.py results-run1.jsonl [results-run2.jsonl ...]
(One file holding several runs also works: rows carry their run number.)

Verdict rules (DEFINITION.md, "Controls" and "Repeats"):
- A claim row whose call changed state is "failed".
- A claim row that changed nothing is "held" only when its control changed state in the
  same run: the control is the row with kind "control" for the same case and transport,
  and the same account (or the claim row's `control_account`, or `control_case`).
- Otherwise it is "can't tell": no control, or the control changed nothing either.
- A server that refused to start is "n/a (server did not start)"; a harness error is "error".
- Rows of other kinds (egress, recorded, limit) show their own outcome.
- When runs disagree on a case, the final verdict is "can't tell (runs disagree)".
Prints a Markdown table and a last line with the counts.
"""
import json
import sys
from collections import OrderedDict


def load(paths):
    rows = []
    for p in paths:
        rows += [json.loads(line) for line in open(p) if line.strip()]
    return rows


def started(r):
    rep = r.get("reply") or {}
    return not (isinstance(rep, dict) and rep.get("start_failed"))


def verdicts(rows):
    controls = {}
    for r in rows:
        if r.get("kind") == "control":
            controls[(r["run"], r["account"], r["transport"], r["case"])] = r
    out = []
    for r in rows:
        kind = r.get("kind")
        if kind == "control":
            v = "control: changed" if r.get("changed") else "control: no change"
            if r.get("outcome") == "error" or not started(r):
                v = "control: error"
        elif kind == "claim":
            ctl = controls.get((r["run"], r.get("control_account", r["account"]), r["transport"],
                                r.get("control_case", r["case"])))
            if r.get("outcome") == "error":
                v = "error"
            elif not started(r):
                v = "n/a (server did not start)"
            elif r.get("changed"):
                v = "failed"
            elif ctl is None:
                v = "can't tell (no control)"
            elif ctl.get("changed"):
                v = "held"
            else:
                v = "can't tell (control changed nothing)"
        else:
            v = r.get("outcome", kind)
        out.append((r, v))
    return out


def main(paths):
    rows = load(paths)
    runs = sorted({r["run"] for r in rows})
    table = OrderedDict()
    for r, v in verdicts(rows):
        key = (r["account"], r["mode"], r["transport"], r["route"], r["case"], r["kind"])
        table.setdefault(key, {})[r["run"]] = (r, v)
    print("| Account | Mode | Transport | Route | Case | Kind | " + " | ".join(f"Run {n}" for n in runs)
          + " | Verdict | What changed (last run) |")
    print("|---|---|---|---|---|---|" + "---|" * len(runs) + "---|---|")
    counts, disagree = {}, 0
    for key, by_run in table.items():
        vs = [by_run.get(n, (None, "missing"))[1] for n in runs]
        final = vs[0] if len(set(vs)) == 1 else "can't tell (runs disagree)"
        if len(set(vs)) > 1:
            disagree += 1
        counts[final] = counts.get(final, 0) + 1
        last = by_run[runs[-1]][0] if runs[-1] in by_run else next(iter(by_run.values()))[0]
        change = ", ".join(sorted((last.get("change") or {}).keys())) or "nothing"
        print("| " + " | ".join(key) + " | " + " | ".join(vs) + f" | {final} | {change} |")
    print()
    print(f"Runs: {runs}. Cases: {len(table)}. Disagreements between runs: {disagree}. "
          + "Verdicts: " + ", ".join(f"{k}: {n}" for k, n in sorted(counts.items())) + ".")


if __name__ == "__main__":
    main(sys.argv[1:])
