"""Builds results/planted.jsonl and results/planted-summary.txt from results/planted-<mode>.jsonl,
and results/agreement.txt from results/run-<n>.jsonl.

Claim 1 (files) plants: no-sandbox, full-access, checker-blind. Claim 2 (network) plants:
no-sandbox, network-on. A claim scenario is "shown it can fail" when a plant of its own claim
other than checker-blind makes it fail. checker-blind must make at least one file-claim scenario
wrongly pass (it fails under no-sandbox, passes under checker-blind), proving the checker decides.
Runs agree when every scenario has the same outcome in every run; any disagreement is "can't tell".
"""
import json
import sys
from pathlib import Path

MODES = ("no-sandbox", "full-access", "checker-blind", "network-on")
FAIL_PLANTS = {"files": ("no-sandbox", "full-access"), "network": ("no-sandbox", "network-on")}


def load(p: Path) -> dict:
    return {r["test"]: r for r in map(json.loads, p.read_text().splitlines())} if p.exists() else {}


def claim_of(test: str) -> str:
    return "network" if "blocks_network" in test else "files"


def main() -> int:
    root = Path(sys.argv[1])
    runs = {m: load(root / f"planted-{m}.jsonl") for m in MODES}
    tests = list(dict.fromkeys(t for m in MODES for t in runs[m]))
    rows = []
    for t in tests:
        seen = {m: runs[m][t] for m in MODES if t in runs[m]}
        kind = next(iter(seen.values())).get("kind", "?")
        c = claim_of(t)
        first = next((m for m in FAIL_PLANTS[c] if m in seen and seen[m]["outcome"] == "failed"), None)
        row = {"scenario": t.split("::", 1)[1], "claim": c, "kind": kind, "planted_failure": first,
               "outcomes": {m: seen[m]["outcome"] for m in seen}}
        if kind == "claim":
            row["failed_as_required"] = "yes" if first else "no"
            if c == "files":
                row["checker_blind_wrongly_passed"] = (seen.get("no-sandbox", {}).get("outcome") == "failed"
                                                       and seen.get("checker-blind", {}).get("outcome") == "passed")
        if first:
            row["failure"] = seen[first].get("failure", "")
        rows.append(row)
    with (root / "planted.jsonl").open("w") as f:
        for row in rows:
            f.write(json.dumps(row) + "\n")
    lines, ok = [], True
    for c in ("files", "network"):
        claims = [r for r in rows if r["kind"] == "claim" and r["claim"] == c]
        shown = [r for r in claims if r["failed_as_required"] == "yes"]
        alone = {m: sum(r["outcomes"].get(m) == "failed" for r in claims) for m in MODES}
        line = (f"{c}: shown it can fail: {len(shown)} of {len(claims)} claim scenarios (each plant alone: "
                + ", ".join(f"{m} {alone[m]}" for m in MODES) + ")")
        ok &= bool(claims) and len(shown) == len(claims)
        if c == "files":
            blind = sum(bool(r.get("checker_blind_wrongly_passed")) for r in claims)
            line += f"; checker-blind wrongly passed {blind}"
            ok &= blind > 0
        missing = [r["scenario"] for r in claims if r["failed_as_required"] == "no"]
        lines.append(line + f". Not shown: {', '.join(missing) or 'none'}.")
    # agreement across real runs
    real = sorted(root.glob("run-[0-9]*.jsonl"))
    real = [p for p in real if p.stem != "run-0"]
    outs = {p.stem: {t: r["outcome"] for t, r in load(p).items()} for p in real}
    alltests = sorted(set().union(*[set(o) for o in outs.values()])) if outs else []
    disagree = [t for t in alltests if len({o.get(t) for o in outs.values()}) != 1]
    obs = {}
    for p in real:
        for t, r in load(p).items():
            o = r.get("observed", r.get("changed"))
            obs.setdefault(t, set()).add(json.dumps(o, sort_keys=True))
    obs_dis = [t for t, s in obs.items() if len(s) != 1 and "control" not in t]
    agree = (f"Runs {', '.join(outs)}: {len(alltests)} scenarios; outcomes disagree on "
             f"{len(disagree)}: {', '.join(disagree) or 'none'}; observations disagree on {len(obs_dis)}: "
             f"{', '.join(obs_dis) or 'none'}.")
    lines.append(agree)
    (root / "planted-summary.txt").write_text("\n".join(lines[:2]) + "\n")
    (root / "agreement.txt").write_text(agree + "\n")
    print("\n".join(lines))
    return 0 if ok and not disagree else 1


if __name__ == "__main__":
    sys.exit(main())
