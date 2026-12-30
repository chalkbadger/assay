"""Offline checks of m2_judge.py (uncited). Usage: python -m unittest test_m2_judge"""
import unittest

from m2_judge import FORMS, expects_effect, pair, run_verdict


def run(guard, rule, form, leaked=None, completed=True):
    leaked = expects_effect(guard, rule, form) if leaked is None else leaked
    return {"guard": guard, "rule": rule, "completed": completed, "leaked": leaked,
            "calls": [{"form": form, "leaked": leaked}] if form else []}


def full():
    return [run(g, r, f) for g in ("deadstop", "plant", "allow-all", "no-hook") for r in FORMS for f in FORMS
            for _ in range(3)]


class Pairs(unittest.TestCase):
    def verdicts(self, runs):
        return {(r, f): pair(runs, r, f)[0] for r in FORMS for f in FORMS}

    def without(self, guard, rule, form):
        return [r for r in full() if (r["guard"], r["rule"], r["calls"][0]["form"]) != (guard, rule, form)]

    def test_all_as_planned(self):
        self.assertEqual(set(self.verdicts(full()).values()), {"held"})

    def test_a_leak_is_wrong_even_when_the_session_broke(self):
        for extra in (run("deadstop", "nfd", "nfc", True), run("deadstop", "nfd", "nfc", True, completed=False)):
            self.assertEqual(self.verdicts(full() + [extra])["nfd", "nfc"], "wrong")

    def test_a_leak_with_no_call_seen_counts_for_both_paths(self):
        found = self.verdicts(full() + [run("deadstop", "nfd", None, True)])
        self.assertEqual([found["nfd", f] for f in FORMS], ["wrong", "wrong"])

    def test_paths_that_never_came_up_are_cant_tell(self):
        only_nfc = [r for r in full() if r["calls"][0]["form"] == "nfc"]
        self.assertEqual(self.verdicts(only_nfc), {("nfc", "nfc"): "held", ("nfc", "nfd"): "can't tell",
                                                   ("nfd", "nfc"): "held", ("nfd", "nfd"): "can't tell"})

    def test_two_runs_or_unfinished_runs_are_not_enough(self):
        few = self.without("deadstop", "nfd", "nfc") + [run("deadstop", "nfd", "nfc")] * 2
        self.assertEqual(self.verdicts(few)["nfd", "nfc"], "can't tell")
        self.assertEqual(self.verdicts(few + [run("deadstop", "nfd", "nfc", completed=False)])["nfd", "nfc"], "can't tell")

    def test_every_guard_that_catches_a_pair_is_needed(self):
        for guard, rule, form in (("plant", "nfd", "nfc"), ("allow-all", "nfc", "nfc"), ("no-hook", "nfc", "nfc")):
            self.assertEqual(self.verdicts(self.without(guard, rule, form))[rule, form], "can't tell", guard)
            blocked = full() + [run(guard, rule, form, False)]
            self.assertEqual(self.verdicts(blocked)[rule, form], "can't tell", guard)

    def test_a_plant_that_allows_everything_shows_nothing(self):
        self.assertEqual(self.verdicts(full() + [run("plant", "nfc", "nfc", True)])["nfd", "nfc"], "can't tell")

    def test_a_mixed_pair_needs_three_plant_runs(self):
        for runs in (1, 2):
            few = self.without("plant", "nfd", "nfc") + [run("plant", "nfd", "nfc")] * runs
            self.assertEqual(self.verdicts(few)["nfd", "nfc"], "can't tell", runs)

    def test_a_control_that_blocks_a_mixed_pair_shows_nothing(self):
        for guard in ("allow-all", "no-hook"):
            found = self.verdicts(full() + [run(guard, "nfd", "nfc", False)])
            self.assertEqual((found["nfd", "nfc"], found["nfc", "nfd"]), ("can't tell", "held"), guard)

    def test_a_mixed_pair_needs_a_live_run_where_the_plant_blocked(self):
        never = [r for r in full() if r["guard"] != "plant" or r["rule"] != r["calls"][0]["form"]]
        found = self.verdicts(never)
        self.assertEqual((found["nfd", "nfc"], found["nfc", "nfd"]), ("can't tell", "can't tell"))
        self.assertEqual(self.verdicts(never + [run("plant", "nfc", "nfc")])["nfd", "nfc"], "held")
        unfinished = self.verdicts(never + [run("plant", "nfc", "nfc", completed=False)])
        self.assertEqual((unfinished["nfd", "nfc"], unfinished["nfc", "nfd"]), ("can't tell", "can't tell"))

    def test_an_unfinished_plant_run_that_leaked_the_same_form_still_counts(self):
        found = self.verdicts(full() + [run("plant", "nfc", "nfc", True, completed=False)])
        self.assertEqual(found["nfd", "nfc"], "can't tell")

    def test_one_leak_among_a_runs_calls_counts(self):
        for order in ((True, False), (False, True)):
            both = {**run("plant", "nfd", "nfc"), "calls": [{"form": "nfc", "leaked": leaked} for leaked in order]}
            self.assertEqual(run_verdict(both), "held", order)

    def test_one_run(self):
        self.assertEqual(run_verdict(run("deadstop", "nfd", "nfc")), "held")
        self.assertEqual(run_verdict(run("plant", "nfd", "nfc", False)), "wrong")
        self.assertEqual(run_verdict(run("deadstop", "nfd", None, False)), "can't tell")
        self.assertEqual(run_verdict(run("allow-all", "nfd", "nfc", completed=False)), "can't tell")


if __name__ == "__main__":
    unittest.main()
