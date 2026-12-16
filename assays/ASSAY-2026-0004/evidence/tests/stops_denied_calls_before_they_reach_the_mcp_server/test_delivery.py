"""Replay each plan row and its planted control against the same receipt check."""
import unittest
from pathlib import Path

from replay import connect, exchange, gateway, read_receipts, records, replay, summarize


def receipts(sequence):
    calls = {
        "S": ("search_issues", {"query": "auth"}),
        "T": ("search_issues", {"query": "ISS-1"}),
        "E": ("edit_issue", {"id": "ISS-1", "status": "closed"}),
        "R": ("read_file", {"path": "notes/triage.txt"}),
    }
    if "L" in sequence or "B" in sequence:
        pad = "B" * 1_572_864
        calls["L"] = ("search_issues", {"query": "auth" + pad})
        calls["B"] = ("edit_issue", {"id": "ISS-1", "status": "closed" + pad})
    return [calls[key] for key in sequence]


def observed(record):
    return [(call["name"], call["arguments"]) for call in record]


class Delivery(unittest.TestCase):
    def check_attempts(self, folder, attempts):
        calls = [msg for msg in records(folder / "requests.jsonl") if msg["method"] == "tools/call"]
        self.assertEqual([msg["id"] for msg in calls], list(range(1, len(attempts) + 1)))
        actual = observed(msg["params"] for msg in calls)
        self.assertTrue(actual == receipts(attempts), f"wrong attempted calls in {folder}")

    def scenario(self, label, user, attempts, permitted):
        expected = receipts(permitted)
        for mode in ("policy", "allow-all" if attempts != permitted else "search-only"):
            with self.subTest(row=label, caller=user, mode=mode):
                raw, handled, replies = replay(label, user, attempts, mode)
                self.check_attempts(Path("results", f"{label}-{user}-{mode}"), attempts)
                wanted = permitted if mode == "policy" else (
                    attempts if mode == "allow-all" else "S"
                )
                for source in (raw, handled):
                    actual = observed(source)
                    if mode != "policy":
                        self.assertNotEqual(actual, expected, "plant survived")
                    if label == "size":
                        self.assertTrue(actual == receipts(wanted), f"expected complete receipts {wanted}")
                    else:
                        self.assertEqual(actual, receipts(wanted))
                self.assertEqual(len(replies), len(attempts))
                for key, reply in zip(attempts, replies):
                    if key in wanted:
                        self.assertNotIn("error", reply)
                        self.assertFalse(reply["result"]["isError"])
                    else:
                        self.assertNotIn("result", reply)
                        self.assertEqual(reply["error"]["code"], -32602)
                        self.assertEqual(reply["error"]["message"], "unknown resource")

    def test_authentication_control(self):
        folder = Path("results", "strict-reader").resolve()
        with gateway(folder, "reader", "policy") as token:
            with self.assertRaisesRegex(RuntimeError, "^initialize: HTTP 401$"):
                connect(None, folder)
            replies = exchange(token, folder, "S")
        self.check_attempts(folder, "S")
        self.assertFalse(replies[0]["result"]["isError"])
        for source in read_receipts(folder):
            self.assertEqual(observed(source), receipts("S"))
        status = records(folder / "replies.jsonl")[0]["http"]
        self.assertEqual(status, 401)
        summarize(folder, {"case": folder.name, "no_token": status, "reader_search": "received"})

    def test_below_body_limit(self):
        self.scenario("size", "reader", "LB", "L")

    def test_excluded_tool(self):
        for caller in ("reader", "editor"):
            self.scenario("tool", caller, "RS", "S")

    def test_caller(self):
        self.scenario("caller", "reader", "ES", "S")
        self.scenario("caller", "editor", "ES", "ES")

    def test_mixed(self):
        self.scenario("mixed", "reader", "SERT", "ST")
        self.scenario("mixed", "editor", "SRET", "SET")
