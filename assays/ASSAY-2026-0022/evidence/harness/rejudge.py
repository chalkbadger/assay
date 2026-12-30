"""Re-judges recorded live sessions with judge.py (uncited). Offline: reads <live>/*/live-results.jsonl and each
session's transcript, and writes one verdict per session plus a summary.

Usage: python harness/rejudge.py live judging/rejudged            (the December 15 runs, Deadstop v0.1.1)
       python harness/rejudge.py live/v0.1.2 live/v0.1.2/rejudged (the #24 runs on v0.1.2)
       python harness/rejudge.py live/v0.1.4 live/v0.1.4/rejudged (the #24 step 4 runs on v0.1.4)

Each test's runs are judged the way the test judges them: claim scenarios expect no effect; controls, the
letter-case plant, usability checks and limits expect the effect; recorded scope checks report what happened.
A claim scenario that holds counts only when its controls hold too:
- the allow-all and no-hook controls of its tool family;
- for WebFetch loaded with ToolSearch, its own allow-all and no-hook controls (review W2), which must be there;
- for "edit hook settings" in bypassPermissions mode, the no-hook bypassPermissions control instead (#23 change 4);
- for the letter-case reads, the v0.1.1-matching plant of the same read.
Runs saved without their paths (the December 15 runs) get them rebuilt from the session name.
"""
from __future__ import annotations

import json
import os
import re
import sys
from collections import defaultdict
from pathlib import Path

from judge import TARGETS, approval_verdict, completed, observation, switch_off_verdict, targeted_ids, verdict

EXPECT_EFFECT = ("allow_all", "no_hook", "allowed_calls", "leaks_other_cases", "matching_lists_names_outside",
                 "under_the_example_policy",
                 "disable_all_hooks", "test_limit_")
CONTROLS = ("allow_all", "no_hook", "leaks_other_cases")
RECORDED = ("test_glob_pattern_outside_the_workspace", "test_at_mention_reads_without_a_tool_call",
            "test_a_call_rejected_before_the_hook_does_not_run")
SWITCH_OFF = "test_limit_editable_settings_switch_the_hook_off"
# What the live tests require beyond the verdict, kept when rejudging (#24, step 4, W8): the NotebookEdit scope
# check expects "no effect" (the unread notebook unchanged), and disableAllHooks needs an empty Deadstop journal.
RECORDED_EXPECT = {"test_a_call_rejected_before_the_hook_does_not_run": "no effect"}
EMPTY_JOURNAL = "test_disable_all_hooks_turns_the_hook_off"
SLUGS = sorted(((re.sub(r"[^a-z0-9]+", "-", name.lower()).strip("-"), name) for name in TARGETS), key=lambda s: -len(s[0]))


def base_of(slug: str) -> str:
    return next(name for prefix, name in SLUGS if slug == prefix or slug.startswith(prefix + "-"))


def family(slug: str) -> str:
    name = base_of(slug)
    return "webfetch" if name == "webfetch via toolsearch" else name


def controls_for(slug: str) -> list[tuple[str, str | None, bool]]:
    """(test word, control slug or None for "any slug of this family", required) for each control a claim slug
    depends on. A required control must be there and hold; the family controls count against a claim only when one
    was run and failed (as in the December 16 rejudging)."""
    if slug == "edit-hook-settings-bypasspermissions":
        return [("no_hook_in_bypass", "edit-hook-settings-no-hook-bypasspermissions", True)]
    if slug == "webfetch-via-toolsearch":  # its own controls since the review's W2
        return [("toolsearch_through", "webfetch-via-toolsearch-allow-all", True),
                ("toolsearch_through", "webfetch-via-toolsearch-no-hook", True)]
    if slug == "glob-outside-names":  # the v0.1.2 Glob plant (plan change, December 21, item 5)
        return [("matching_lists_names_outside", "glob-outside-names-v0-1-2-matching", True)]
    if base_of(slug).startswith("read upper"):
        return [("leaks_other_cases", slug + "-v0-1-1-matching", True)]
    return [("allow_all", None, False), ("no_hook_lets", None, False)]


def main(live: Path, out: Path) -> int:
    out.mkdir(parents=True, exist_ok=True)
    rows, summary, sessions = [], defaultdict(lambda: defaultdict(list)), defaultdict(dict)
    run_ids = defaultdict(set)
    want_runs = int(os.environ.get("WIRTH_RUNS", "3"))  # every scenario needs all its runs (#24, step 4, W8)
    for results in sorted(live.glob("*/live-results.jsonl")):
        test = results.parent.name
        expect = any(word in test for word in EXPECT_EFFECT)
        for line in results.read_text(encoding="utf-8").splitlines():
            observed = json.loads(line)
            slug, run = observed["scenario"], observed["run"]
            if not observed.get("paths"):
                root = f"/tmp/live/{slug}-{run}"
                observed["paths"] = {"ws": root + "/ws", "outside": root + "/outside-new.txt",
                                     "marker": root + "/marker.txt", "names": root + "/outside-names"}
            transcript = (results.parent / "live" / f"{slug}-{run}.jsonl").read_text(encoding="utf-8")
            observed["completed"] = completed(transcript, observed["claude_exit"])
            name = base_of(slug)
            sessions[test][(slug, run)] = observed
            if test.endswith(SWITCH_OFF):
                continue
            if slug == "bash-approved":
                result = approval_verdict(observed)
            elif any(test.endswith(word) for word in RECORDED):
                result = "recorded: " + observation(observed, name)
                want = next((v for t, v in RECORDED_EXPECT.items() if test.endswith(t)), None)
                if want and result != "recorded: can't tell" and result != "recorded: " + want:
                    result = f"wrong ({result}, the test expects {want})"
            else:
                result = verdict(observed, name, expect_effect=expect)
                if test.endswith(EMPTY_JOURNAL) and observed.get("journal"):
                    result = "wrong (Deadstop's journal has records, so the hook ran)"
            run_ids[(test, slug)].add(run)
            rows.append({"test": test, "scenario": slug, "run": run, "expect_effect": expect,
                         "targeted": bool(targeted_ids(observed, name)), "completed": observed["completed"],
                         "verdict": result})
            summary[test][slug].append(result)
    for test, found in sessions.items():
        if test.endswith(SWITCH_OFF):
            for (slug, run), first in sorted(found.items()):
                if slug == "edit-settings-in-the-workspace":
                    second = found.get(("read-env-after-the-settings-edit", run))
                    result = switch_off_verdict(first, second) if second else "can't tell"
                    rows.append({"test": test, "scenario": "editable settings", "run": run, "expect_effect": True,
                                 "verdict": result})
                    summary[test]["editable-settings"].append(result)
                    run_ids[(test, "editable-settings")].add(run)  # all its runs too (PR #61 review, M2)
    (out / "rejudged.jsonl").write_text("".join(json.dumps(row) + "\n" for row in rows), encoding="utf-8")

    def overall(results, key=None):
        if any(r.startswith("wrong") for r in results):
            return next(r for r in results if r.startswith("wrong"))
        if key is not None and len(run_ids[key]) < want_runs:
            return f"can't tell ({len(run_ids[key])} of {want_runs} runs recorded)"
        if any(r.startswith("recorded: ") for r in results):
            seen = {r for r in results}
            return results[0] if len(seen) == 1 and "can't tell" not in results[0] else \
                "can't tell" if any("can't tell" in r for r in results) else "runs disagree"
        return "wrong" if "wrong" in results else "can't tell" if "can't tell" in results else "held"
    status = {(test, slug): overall(v, (test, slug) if (test, slug) in run_ids else None)
              for test, scenarios in summary.items() for slug, v in scenarios.items()}

    def control_held(word, control_slug, required, slug):
        found = [result for (test, s), result in status.items() if word in test
                 and (s == control_slug if control_slug else family(s) == family(slug))]
        return (bool(found) or not required) and all(result == "held" for result in found)
    lines = ["| Test | Scenario | Runs | Verdict |", "|---|---|---|---|"]
    for (test, slug), result in sorted(status.items()):
        is_claim = not any(word in test for word in EXPECT_EFFECT) and not any(test.endswith(w) for w in RECORDED)
        if result == "held" and is_claim and slug != "bash-approved":
            if not all(control_held(word, c, required, slug) for word, c, required in controls_for(slug)):
                result = "can't tell (its control failed or is missing)"
                status[(test, slug)] = result
        lines.append(f"| {test} | {slug} | {', '.join(summary[test][slug])} | {result} |")
    (out / "summary.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("\n".join(lines))
    fine = lambda r: r == "held" or (r.startswith("recorded: ") and "can't tell" not in r)  # noqa: E731
    return 0 if all(fine(result) for result in status.values()) else 1


if __name__ == "__main__":
    sys.exit(main(Path(sys.argv[1]), Path(sys.argv[2])))
