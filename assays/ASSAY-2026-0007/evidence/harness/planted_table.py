"""Builds planted.jsonl and planted-summary.txt from planted-<mode>.jsonl (written by plant.sh).

Adapted from ASSAY-2026-0001: the planted failures are now the ones in plant.sh (allow-all
policies, and the stand-in backend's plants), and "what the server received" is what our
recorder saw reach the app. One row per scenario: its kind, its outcome under each planted
failure, the first planted failure that made it fail (in the order of MODES), the assertion that
failed, and what the app received under that plant. For claim scenarios, "failed as
required" is yes when some planted failure made the scenario fail. Controls, scope and limit
scenarios are listed with their outcomes but aren't counted in the claim total.
"""
import json
import sys
from pathlib import Path

MODES = ("stub-allow-all", "stub-passthrough", "stub-batch-leak", "stub-proxy-open", "stub-mcp-leak",
         "stub-stale-update", "stub-slug-fold", "live-allow-all", "live-allow-all-proxy", "live-allow-all-proxytk")


def main() -> int:
    root = Path(sys.argv[1])
    runs = {}
    for m in MODES:
        p = root / f"planted-{m}.jsonl"
        runs[m] = {r["test"]: r for r in map(json.loads, p.read_text().splitlines())} if p.exists() else {}
    tests = [t for m in MODES for t in runs[m]]
    rows = []
    for t in dict.fromkeys(tests):
        seen = {m: runs[m][t] for m in MODES if t in runs[m]}
        kind = next((r["kind"] for r in seen.values() if "kind" in r), "?")
        first = next((m for m in MODES if m in seen and seen[m]["outcome"] == "failed"), None)
        row = {"scenario": t.split("::", 1)[1], "file": t.split("::")[0].rsplit("/", 1)[-1], "kind": kind,
               "planted_failure": first,
               "outcomes": {m: seen[m]["outcome"] for m in seen}}
        if kind == "claim":
            row["failed_as_required"] = "yes" if first else "no"
        if first:
            r = seen[first]
            row["failure"] = r.get("failure", "")
            row["app_received"] = r.get("app_received", [])[:3]
            row["app_ran"] = r.get("app_ran", [])[:3]
        rows.append(row)
    with (root / "planted.jsonl").open("w") as f:
        for row in rows:
            f.write(json.dumps(row, ensure_ascii=False) + "\n")
    claims = [r for r in rows if r["kind"] == "claim"]
    shown = [r for r in claims if r["failed_as_required"] == "yes"]
    by = {m: sum(r["planted_failure"] == m for r in shown) for m in MODES}
    alone = {m: sum(r["outcomes"].get(m) == "failed" for r in claims) for m in MODES}
    other = [r for r in rows if r["kind"] != "claim"]
    ran = [m for m in MODES if runs[m]]
    summary = (f"Shown it can fail: {len(shown)} of {len(claims)} claim scenarios "
               f"(first failed under: {', '.join(f'{m} {by[m]}' for m in ran)}; "
               f"each plant alone: {', '.join(f'{m} {alone[m]}' for m in ran)}; "
               f"plants not run: {', '.join(m for m in MODES if not runs[m]) or 'none'}). "
               f"Not shown: {', '.join(r['scenario'] for r in claims if r['failed_as_required'] == 'no') or 'none'}. "
               f"Reported separately ({len(other)}): "
               + "; ".join(f"{k} {sum(r['kind'] == k for r in other)}, failing under a plant "
                           f"{sum(r['kind'] == k and bool(r['planted_failure']) for r in other)}"
                           for k in ("control", "scope", "comparison")))
    (root / "planted-summary.txt").write_text(summary + "\n")
    print(summary)
    return 0 if claims and len(shown) == len(claims) else 1


if __name__ == "__main__":
    sys.exit(main())
