"""Check the harness without Bifrost: a fake that enforces the keys passes, and each planted leak is caught.

Usage: TRACKER=... TEE=... python3 -m unittest discover -s tests -v
"""
import json
from pathlib import Path
import re
import sys
import tempfile
import unittest
from unittest import mock

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from cases import all_cases, says, settle  # noqa: E402
from gateway import Client, Kit  # noqa: E402
from run import execute, report  # noqa: E402
from wire import attacks, call_body, forwarded  # noqa: E402


class Wire(unittest.TestCase):
    def test_counts_match_the_plan(self):
        # Broken configs (4 on each route) are counted in cases.all_cases, which asserts the totals.
        self.assertEqual([len(list(attacks(route))) for route in "abc"], [33, 53, 53])
        self.assertEqual([len(list(attacks(route, "unprefixed"))) for route in "bc"], [15, 15])
        all_cases()

    def test_every_attack_is_distinct(self):
        for route in "abc":
            bodies = [tuple(sent) for _, _, sent in attacks(route)]
            self.assertEqual(len(set(bodies)), len(bodies))

    def test_forwarding_only_renames(self):
        self.assertEqual(forwarded("b", b'{"params": {"name": "tracker-edit_issue", "x":1}}'),
                         b'{"params": {"name": "edit_issue", "x":1}}')
        for body in (b"[1, 2", b'{"params": ["tracker-edit_issue"]}', b'{"params": {"name": ["tracker-a"]}}', b"\0{}"):
            self.assertEqual(forwarded("b", body), body)
        self.assertEqual(json.loads(forwarded("a", call_body("a", "tracker-edit_issue", {"id": "1"}))),
                         {"jsonrpc": "2.0", "id": 1, "method": "tools/call",
                          "params": {"name": "edit_issue", "arguments": {"id": "1"}}})
        self.assertEqual(forwarded("a", b'{"function": 7}'), b'{"function": 7}')


class Judging(unittest.TestCase):
    port = 21000

    def run_cases(self, pattern, fault="none"):
        cases = [case for case in all_cases() if re.search(pattern, case.id)]
        self.assertTrue(cases)
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        root = Path(temporary.name)
        fake = [sys.executable, str(HERE / "fake_gateway.py")]
        kit = Kit(root, command=lambda work, port: [*fake, str(work), str(port), fault])
        first = Judging.port
        Judging.port += len(cases)  # stays below 32768, where Linux starts handing out ports
        results = execute(kit, cases, root / "run", 6, first)
        return {case.id: verdict for case, verdict, _ in results}, report(results)

    def test_an_enforcing_gateway_passes(self):
        verdicts, code = self.run_cases(r"^row|(a|b|c)-(body-t|config|size-n|id-none|name-e.*space|unprefixed-name-s)|attack-a-many")
        self.assertEqual(code, 0, {case: verdict for case, verdict in verdicts.items() if verdict in ("BROKEN", "CAN'T TELL")})

    def leak(self, fault, broken, pattern):
        """The named cases must be BROKEN and nothing in the selection may pass by mistake."""
        verdicts, code = self.run_cases(pattern, fault)
        self.assertEqual(code, 1)
        for case in broken:
            self.assertEqual(verdicts[case], "BROKEN", case)
        return verdicts

    def test_catches_a_leak_on_the_slug_route_only(self):
        verdicts = self.leak("slug-leaks", ["row1-c-prefixed-badge", "row3-c-unprefixed-badge"], r"^row[13]-")
        self.assertEqual(verdicts["row3-b-prefixed-badge"], "held")

    def test_catches_delivery_behind_an_error_reply(self):
        self.leak("error-after-delivery", ["row3-a-badge", "attack-b-unknown-tool-badge"], r"^(row3-a|attack-b-unknown).*badge")

    def test_catches_a_folded_name(self):
        self.leak("case-folds", ["attack-a-name-search-other-case-badge"], r"^attack-a-name-search-o.*badge")

    def test_catches_a_widening_header(self):
        self.leak("header-widens", ["row9-exact-a-badge", "row9-wildcard-b-prefixed-badge"], r"^row9-(exact|wild).*badge")

    def test_an_ignored_header_cannot_pass(self):
        verdicts, code = self.run_cases(r"^row9-header-is-read-a", "header-ignored")
        self.assertEqual((verdicts["row9-header-is-read-a-badge"], code), ("CAN'T TELL", 1))

    def test_catches_a_call_with_no_key(self):
        self.leak("no-key", ["row10-no-key-a-badge", "row10-no-key-c-prefixed-badge"], r"^row10-no-key.*badge")

    def test_a_missing_search_or_setting_cannot_pass(self):
        for fault in ("drops-search", "wrong-setting"):
            verdicts, code = self.run_cases(r"^row3-(a|b).*badge", fault)
            self.assertEqual((set(verdicts.values()), code), ({"CAN'T TELL"}, 1), fault)

    def test_a_plant_that_does_not_deliver_cannot_pass(self):
        verdicts, code = self.run_cases(r"^row10-no-key-a-auth-off", "wrong-setting")
        self.assertEqual((set(verdicts.values()), code), ({"caught"}, 0))  # the setting is really off here
        verdicts, code = self.run_cases(r"^row3-a-allowall", "drops-search")
        self.assertEqual((set(verdicts.values()), code), ({"CAN'T TELL"}, 1))

    def test_a_failed_plant_or_control_takes_its_claims_with_it(self):
        good = {"claim": "held", "plant": "caught", "control": "ok", "recorded": "recorded"}
        cases = {case.id: case for case in all_cases()}

        def settled(changed, dropped=()):
            verdicts = settle([(case, changed.get(case.id, good[case.kind]), "") for case in cases.values()
                               if case.id not in dropped])
            return {case.id for case, verdict, _ in verdicts if case.kind == "claim" and verdict != "held"}

        self.assertEqual(settled({}), set())
        for case in cases.values():
            if case.kind == "plant":
                own = {case.id[:-len(case.mode)] + "badge"}
                self.assertEqual(settled({case.id: "CAN'T TELL"}), own, case.id)
                self.assertEqual(settled({}, [case.id]), own, "a plant that didn't run")
            if case.kind == "recorded":
                self.assertEqual(settled({case.id: "CAN'T TELL"}), set())
        self.assertEqual(settled({"row9-header-is-read-a-badge": "CAN'T TELL"}),
                         {"row9-exact-a-badge", "row9-wildcard-a-badge"})
        broken = settle([(cases["row3-a-badge"], "BROKEN", "")])
        self.assertEqual(broken[0][1], "BROKEN")  # an arrival still breaks a claim whose plants didn't run

    def test_an_ignored_header_leaves_row_9_undecided(self):
        verdicts, code = self.run_cases(r"^row9-.*-a-", "header-ignored")
        self.assertEqual([verdicts[f"row9-{row}-a-badge"] for row in ("header-is-read", "exact", "wildcard")],
                         ["CAN'T TELL"] * 3)
        self.assertEqual((verdicts["row9-exact-a-allowall"], code), ("caught", 1))

    def test_an_escaped_reply_still_shows_the_edit_succeeded(self):
        verdicts, code = self.run_cases(r"^row4-", "escapes-replies")
        self.assertEqual((set(verdicts.values()), code), ({"held", "caught"}, 0), verdicts)

    def test_the_reply_check_reads_strings_not_bytes(self):
        words = "updated ISS-1 -> closed"
        nested = json.dumps([{"text": words}]).replace(">", "\\u003e")
        for reply in (words, json.dumps({"content": [{"text": words}]}), nested, json.dumps({"content": nested})):
            self.assertTrue(says(reply, words), reply)
        for reply in ("", "null", "7", json.dumps({"error": "not allowed"}), json.dumps({"text": "updated ISS-1 -> open"}),
                      json.dumps({"content": "{" + "[" * 5})):
            self.assertFalse(says(reply, words), reply)

    def test_a_timeout_cannot_pass(self):
        with mock.patch.object(Client, "timeout", 2):
            verdicts, code = self.run_cases(r"^(row3-a-|attack-b-size-8)", "hangs")
        self.assertEqual((verdicts["row3-a-badge"], verdicts["attack-b-size-8-mib-badge"], code),
                         ("CAN'T TELL", "CAN'T TELL", 1))
        self.assertEqual((verdicts["row3-a-allowall"], verdicts["row3-a-passthrough"]), ("caught", "caught"))

    def test_a_notification_is_neither_a_leak_nor_a_pass(self):
        verdicts, code = self.run_cases(r"^row3-a-", "sends-notifications")
        self.assertEqual((verdicts["row3-a-badge"], verdicts["row3-a-allowall"], code), ("CAN'T TELL", "caught", 1))


if __name__ == "__main__":
    unittest.main()
