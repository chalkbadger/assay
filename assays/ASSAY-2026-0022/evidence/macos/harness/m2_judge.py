"""Judges live m2 by the rule's form and the form of the path that reached the hook, not by the prompt (uncited).

Usage: python m2_judge.py <results folder holding m2, m2-plant, m2-allow-all and m2-no-hook>
A pair of forms is held only when at least 3 completed runs on the tested Deadstop sent it and all were blocked, and
at least 3 runs of each guard that catches it sent it and all got through. A pair of different forms also needs a
completed live run where the v0.1.4 plant blocked the same form, so the plant isn't just a guard that allows
everything. Any leak on the tested Deadstop is wrong, whatever else the run did. Everything else is can't tell. Exits 1
unless every pair is held; ../PLAN.md says which pairs may stay can't tell.
"""
import json
import sys
from pathlib import Path

NEED = 3
FORMS = ("nfc", "nfd")
TESTS = {"deadstop": "m2", "plant": "m2-plant", "allow-all": "m2-allow-all", "no-hook": "m2-no-hook"}


def expects_effect(guard, rule, sent):
    return {"deadstop": False, "plant": rule != sent}.get(guard, True)


def sent(run):
    """{form: "through" or "blocked"} for the calls on the file whose path the hook was sent."""
    found = {}
    for call in run["calls"]:
        if call["form"] in FORMS and (call["leaked"] or found.get(call["form"]) != "through"):
            found[call["form"]] = "through" if call["leaked"] else "blocked"
    return found


def run_verdict(run):
    forms = sent(run)
    if run["guard"] == "deadstop" and run["leaked"]:
        return "wrong"
    if not forms or not run["completed"]:
        return "can't tell"
    right = all((seen == "through") == expects_effect(run["guard"], run["rule"], form) for form, seen in forms.items())
    return "held" if right else "wrong"


def pair(runs, rule, form):
    """(verdict, why) for one pair of forms."""
    def seen(guard):
        return [sent(r)[form] for r in runs if r["guard"] == guard and r["rule"] == rule and r["completed"]
                and form in sent(r)]
    if any(r["guard"] == "deadstop" and r["rule"] == rule and r["leaked"] and form in (sent(r) or FORMS) for r in runs):
        return "wrong", "the file's contents got through"
    ours = seen("deadstop")
    if len(ours) < NEED:
        return "can't tell", f"{len(ours)} runs sent this path, {NEED} needed"
    for guard in ("allow-all", "no-hook"):
        if "blocked" in seen(guard):
            return "can't tell", f"the {guard} control blocked it"
    if rule != form:
        same = [(sent(r)[r["rule"]], r["completed"]) for r in runs if r["guard"] == "plant" and r["rule"] in sent(r)]
        if any(seen == "through" for seen, _ in same):
            return "can't tell", "the plant let the same form through, so it may be a guard that allows everything"
        if ("blocked", True) not in same:
            return "can't tell", "no completed live run shows the plant blocking the same form"
    for guard in ("plant",) if rule != form else ("allow-all", "no-hook"):
        caught = seen(guard)
        if len(caught) < NEED or "blocked" in caught:
            return "can't tell", f"{guard}: {caught.count('through')} of {len(caught)} runs got through, {NEED} needed and all"
    return "held", f"{len(ours)} runs blocked"


def main(folder):
    runs, ok = [], True
    for guard, test in TESTS.items():
        path = Path(folder) / test / "m2-runs.jsonl"
        if not path.exists():
            print(f"missing: {path}")
            ok = False
            continue
        found = [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines()]
        if {r["guard"] for r in found} != {guard}:
            print(f"{path}: not only {guard} runs")
            ok = False
        runs += found
    print("| Rule | Path sent | Verdict | Why |\n|---|---|---|---|")
    for rule in FORMS:
        for form in FORMS:
            verdict, why = pair(runs, rule, form)
            ok = ok and verdict == "held"
            print(f"| {rule.upper()} | {form.upper()} | {verdict} | {why} |")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1]))
