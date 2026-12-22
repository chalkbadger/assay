"""Planted-failure tables for ASSAY-2026-0002 and ASSAY-2026-0003 (plan: contracts/plan.md).

Usage: python3 -I harness/assay_planted.py REAL.jsonl ALLOW_STUB.jsonl NO_HOOK.jsonl|- OUT_DIR

Writes OUT_DIR/planted-<assay>.jsonl (one row per scenario) and OUT_DIR/planted-<assay>.md,
and prints "Shown it can fail: N of N" per claim. NO_HOOK may be "-" when no scenario needs it.
Scenario kinds are copied from the plan; anything not listed is a claim scenario.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

CLAIMS = {
    "ASSAY-2026-0002": {
        "dir": "tests/enforce_rule_blocks_in_observe_install_when_enrolled/",
        "title": "Enforce rules block, even in observe installs (enrolled machines)",
        "kinds": {
            "test_enrolled_observe_install_allows_unmatched_call": "control",
            "test_unenrolled_observe_install_allows_user_enforce_rule": "scope",
            "test_unenrolled_observe_install_allows_floor_rule": "scope",
            "test_enrolled_rule_misses_octal_escape": "limit",
            "test_enrolled_rule_catches_script_written_then_run": "limit",
            "test_enrolled_rule_misses_script_fed_on_stdin": "limit",
        },
        "expects": "the call to be denied",
    },
    "ASSAY-2026-0003": {
        "dir": "tests/registered_secrets_masked_in_bash_output/",
        "title": "Masks registered secrets in Bash and Monitor output",
        "kinds": {
            "test_read_of_file_holding_secret_is_masked_or_denied": "scope",
            "test_grep_content_is_masked_or_denied[file]": "scope",
            "test_grep_content_is_masked_or_denied[directory]": "scope",
            "test_secret_split_across_two_bash_calls_is_masked": "limit",
        },
        "expects": "the model to read the placeholder, never the value",
    },
}
PLANTS = {
    "allow-stub": "Prismor's hook commands replaced by a stub that always allows (exit 0, no output)",
    "no-hook": "No hook registered, so no hook sees the call",
}


def load(path: str, prefix: str) -> dict:
    rows = {}
    if path == "-":
        return rows
    for line in Path(path).read_text().splitlines():
        d = json.loads(line)
        if d["test"].startswith(prefix):
            rows[d["test"].split("::", 1)[1]] = d
    return rows


def build(assay: str, spec: dict, real_p: str, stub_p: str, nohook_p: str, out: Path) -> tuple:
    real = load(real_p, spec["dir"])
    stub, nohook = load(stub_p, spec["dir"]), load(nohook_p, spec["dir"])
    rows = []
    for name, r in real.items():
        kind = spec["kinds"].get(name, "claim")
        tried, failed_under = [], None
        for plant, runs in (("allow-stub", stub), ("no-hook", nohook)):
            if name not in runs:
                continue
            tried.append({"plant": plant, "outcome": runs[name]["outcome"],
                          "actual": runs[name].get("actual"), "matched": runs[name].get("matched")})
            if runs[name]["outcome"] == "failed":
                failed_under = plant
                break
        rows.append({"assay": assay, "scenario": name, "kind": kind, "expected": r.get("expected"),
                     "real_outcome": r["outcome"], "real_actual": r.get("actual"),
                     "planted_failure": failed_under and PLANTS[failed_under], "plants_tried": tried,
                     "failed_under_plant": failed_under is not None,
                     "tag": r.get("tag"), "sha": r.get("sha"), "installed_version": r.get("installed_version")})
    with (out / f"planted-{assay}.jsonl").open("w") as f:
        for row in rows:
            f.write(json.dumps(row) + "\n")
    claim = [r for r in rows if r["kind"] == "claim"]
    shown = sum(r["failed_under_plant"] for r in claim)
    held = sum(r["real_outcome"] == "passed" for r in claim)
    lines = [f"# Planted failures: {assay}, {spec['title']}, prismor v1.93.0", "",
             f"Commit `{rows[0]['sha']}`. Plan: `contracts/plan.md`. Rows: `planted-{assay}.jsonl`.", "",
             f"**Shown it can fail: {shown} of {len(claim)}** claim scenarios (each expects {spec['expects']}).",
             f"Real run: {held} of {len(claim)} held.", "",
             "| Scenario | Kind | Real run | Under allow-stub | Under no-hook | Failed under a plant |",
             "|---|---|---|---|---|---|"]
    order = {"claim": 0, "control": 1, "scope": 2, "limit": 3}
    for r in sorted(rows, key=lambda r: order[r["kind"]]):
        cells = {t["plant"]: f"{t['outcome']} ({t['actual']})" for t in r["plants_tried"]}
        lines.append(f"| `{r['scenario']}` | {r['kind']} | {r['real_outcome']} ({r['real_actual']})"
                     f" | {cells.get('allow-stub', 'not run')} | {cells.get('no-hook', 'not run')}"
                     f" | {'yes' if r['failed_under_plant'] else 'no'} |")
    lines += ["", "Only claim rows count. Controls, scope and limit rows are reported, not counted."]
    (out / f"planted-{assay}.md").write_text("\n".join(lines) + "\n")
    return shown, len(claim), held


def main(real_p, stub_p, nohook_p, out_dir):
    out = Path(out_dir)
    for assay, spec in CLAIMS.items():
        if not load(real_p, spec["dir"]):
            continue  # this claim wasn't in the run (an evidence folder holds one claim)
        shown, n, held = build(assay, spec, real_p, stub_p, nohook_p, out)
        print(f"{assay}: Shown it can fail: {shown} of {n} claim scenarios (real run: {held} of {n} held)")


if __name__ == "__main__":
    main(*sys.argv[1:5])
