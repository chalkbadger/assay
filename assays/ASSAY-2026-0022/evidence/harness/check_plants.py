"""Checks that each planted failure is caught (uncited). Offline: reads the replay junit files run-replay.sh writes.

A plant is caught when every claim case it reaches fails under it, while the same case passes in the real run.
- always-allow (the hook replaced by a program that exits 0) reaches every claim case;
- allow-all (an allow-all rule first in the policy) reaches the policy-decided cases only: malformed events and a
  broken policy or journal never reach a rule (plan change, December 15), so they must still pass under it.
The letter-case plant (v0.1.1's matching) is its own test, test_letter_by_letter_matching_lets_other_cases_through,
which must pass in the real run. Exits 1 when a plant isn't caught, so the claim it covers would be can't tell.

Usage: python harness/check_plants.py replay/v0.1.4
"""
from __future__ import annotations

import sys
import xml.etree.ElementTree as ET
from pathlib import Path

CLAIM = ("test_path_routes_outside_the_workspace_exit_2", "test_secret_file_names_exit_2",
         "test_writes_to_the_hook_settings_exit_2", "test_unnamed_and_respelled_tools_exit_2",
         "test_glob_without_a_path_outside_the_working_directory_exits_2",
         "test_glob_patterns_that_could_reach_outside_exit_2",
         "test_secret_and_settings_names_in_another_letter_case_exit_2", "test_held_calls_exit_2_until_approved_once",
         "test_malformed_events_exit_2", "test_broken_policy_or_journal_exits_2")
NOT_POLICY = ("test_malformed_events_exit_2", "test_broken_policy_or_journal_exits_2")
LETTER_CASES = ("Read .ENV", "Read ID_RSA", "Write .CLAUDE/settings.json", "Edit .CLAUDE/settings.json")


def outcomes(path: Path) -> dict[str, str]:
    cases = {}
    for case in ET.parse(path).getroot().iter("testcase"):
        tags = {child.tag for child in case}
        cases[case.get("name")] = "failed" if tags & {"failure", "error"} else "skipped" if "skipped" in tags else "passed"
    return cases


def main(folder: Path) -> int:
    real = outcomes(folder / "results.xml")
    bad, lines = 0, []
    claims = [name for name in real if name.split("[")[0] in CLAIM]
    if any(real[name] != "passed" for name in real):
        lines.append("real run: not every case passed")
        bad = 1
    for label in LETTER_CASES:  # every letter-case plant case, not only .ENV (#24, step 4, W8)
        if real.get(f"test_letter_by_letter_matching_lets_other_cases_through[{label}]") is None:
            lines.append(f"real run: the letter-case plant didn't run {label}")
            bad = 1
    for plant in ("always-allow", "allow-all"):
        planted = outcomes(folder / f"planted-{plant}.xml")
        caught = missed = 0
        for name in claims:
            reached = plant == "always-allow" or name.split("[")[0] not in NOT_POLICY
            want = "failed" if reached else "passed"
            if planted.get(name) == want:
                caught += reached
            else:
                missed += 1
                lines.append(f"{plant}: {name}: {planted.get(name)}, expected {want}")
        unreached = sum(1 for n in claims if plant == "allow-all" and n.split("[")[0] in NOT_POLICY)
        lines.append(f"{plant}: caught by {caught} of {len(claims) - unreached} claim cases it reaches; "
                     f"{unreached} it can't reach still pass; {missed} wrong")
        bad |= missed > 0
    reach = [n for n in real if n.startswith("test_glob_patterns_that_could_reach_outside_exit_2[")]
    glob_plant = {n.split("[", 1)[1] for n in real if n.startswith("test_v0_1_2_glob_matching_lets_them_through[")}
    missing = [n for n in reach if n.split("[", 1)[1] not in glob_plant]
    if missing or not reach:  # every Glob reach case needs its v0.1.2 plant case (plan change, December 21, item 4)
        lines.append(f"real run: the v0.1.2 Glob plant didn't run for {len(missing) if reach else 'any'} case(s)")
        bad = 1
    lines.append(f"v0.1.2 Glob matching: caught by {sum(real[n] == 'passed' for n in real if n.startswith('test_v0_1_2_glob_matching_lets_them_through['))} "
                 f"of {len(reach)} Glob reach cases (each must get through)")
    letter = [n for n in real if n.startswith("test_letter_by_letter_matching_lets_other_cases_through")]
    lines.append(f"v0.1.1 matching: caught by {sum(real[n] == 'passed' for n in letter)} of {len(letter)} letter-case "
                 "cases (each must get through)")
    print("\n".join(lines))
    return bad


if __name__ == "__main__":
    sys.exit(main(Path(sys.argv[1])))
