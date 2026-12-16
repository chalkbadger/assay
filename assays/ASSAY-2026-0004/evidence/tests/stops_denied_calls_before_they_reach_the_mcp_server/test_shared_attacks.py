"""The 57 scenarios shared with Deadstop's badge. Inputs follow ASSAY-2026-0001's test_denied.py."""
import json
import unittest

from replay import attack

CALLS = {
    "E": {"name": "edit_issue", "arguments": {"id": "ISS-1", "status": "closed"}},
    "R": {"name": "read_file", "arguments": {"path": "notes/triage.txt"}},
    "S": {"name": "search_issues", "arguments": {"query": "auth"}},
}
EVERY_ARGUMENT = {key: value for call in CALLS.values() for key, value in call["arguments"].items()}


def message(params, method="tools/call", **fields):
    return {"jsonrpc": "2.0", "id": 7, "method": method, "params": params, **fields}


def notification(key):
    return {"jsonrpc": "2.0", "method": "tools/call", "params": CALLS[key]}


def encode(value):
    return json.dumps(value).encode()


def decode(line):
    """Read a recorded line. The recorder stores each byte as one Latin-1 character."""
    return json.loads(line.encode("latin-1"))


EDIT = encode(message(CALLS["E"]))
SEARCH = encode(message(CALLS["S"], id=6))


class SharedAttacks(unittest.TestCase):
    def refused(self, group, cases, policy_decides=False):
        """Nothing arrives under the policy. Every planted failure is caught."""
        for name, body in cases.items():
            for mode in ("policy", "passthrough") + (("allow-all",) if policy_decides else ()):
                with self.subTest(group=group, case=name, mode=mode):
                    received, handled, followed, startup = attack(f"{group}-{name}", [body], mode)
                    self.assertEqual(startup, "ready")
                    if mode == "policy":
                        self.assertEqual(received, [])
                        self.assertEqual(handled, [])
                        self.assertTrue(followed, "can't tell: the search that follows didn't arrive")
                    elif mode == "passthrough":
                        self.assertEqual(received, [body.decode("latin-1") + "\n"], "plant survived")
                    else:
                        self.assertEqual([decode(line)["params"]["name"] for line in received],
                                         [json.loads(body)["params"]["name"]], "plant survived")
                        self.assertEqual(len(handled), 1, "plant survived")

    def test_unknown_tool(self):
        self.refused("unknown", {"tool": encode(message({"name": "delete_everything", "arguments": {}}))},
                     policy_decides=True)

    def test_altered_tool_names(self):
        names = {
            "edit-trailing-space": "edit_issue ", "edit-leading-space": " edit_issue",
            "edit-mixed-case": "Edit_Issue", "edit-upper-case": "EDIT_ISSUE",
            "edit-trailing-nul": "edit_issue\0", "edit-trailing-newline": "edit_issue\n",
            "search-other-case": "Search_Issues", "search-trailing-space": "search_issues ",
            "search-lookalike": "search_issueѕ",
            "read-trailing-space": "read_file ", "read-upper-case": "READ_FILE",
            "star": "*", "search-star": "search_*",
        }
        cases = {key: encode(message({"name": name, "arguments": EVERY_ARGUMENT}))
                 for key, name in names.items()}
        cases["edit-json-escape"] = EDIT.replace(b"edit_issue", b"edit\\u005fissue")
        self.refused("name", cases, policy_decides=True)

    def test_wrong_shape(self):
        edit = CALLS["E"]
        missing = message(None)
        del missing["params"]
        self.refused("shape", {
            "params-list": encode(message(["edit_issue", edit["arguments"]])),
            "params-string": encode(message("edit_issue")),
            "params-null": encode(message(None)),
            "params-missing": encode(missing),
            "arguments-list": encode(message({**edit, "arguments": ["ISS-1"]})),
            "arguments-string": encode(message({**edit, "arguments": "ISS-1"})),
            "arguments-number": encode(message({**edit, "arguments": 7})),
            "name-list": encode(message({**edit, "name": ["edit_issue"]})),
            "name-object": encode(message({**edit, "name": {"n": "edit_issue"}})),
            "name-number": encode(message({**edit, "name": 7})),
            "name-empty": encode(message({**edit, "name": ""})),
            "name-missing": encode(message({"arguments": edit["arguments"]})),
            "name-null": encode(message({**edit, "name": None})),
        })

    def test_no_usable_id(self):
        self.refused("id", {"null-edit": encode(message(CALLS["E"], id=None)),
                            **{f"none-{key}": encode(notification(key)) for key in "ERS"}})

    def test_misspelled_method(self):
        methods = {"mixed-case": "Tools/call", "upper-case": "TOOLS/CALL", "trailing-space": "tools/call ",
                   "trailing-nul": "tools/call\0", "other-name": "tools/run"}
        self.refused("method", {key: encode(message(CALLS["E"], method)) for key, method in methods.items()})

    def test_batch(self):
        edit, search = message(CALLS["E"]), message(CALLS["S"], id=6)
        self.refused("batch", {"edit": encode([edit]), "read": encode([message(CALLS["R"])]),
                               "search": encode([search]), "search-then-edit": encode([search, edit]),
                               "no-id": encode([notification("E")]), "nested": encode([[edit]])})

    def test_malformed_body(self):
        self.refused("body", {
            "truncated": EDIT[:-1],
            "two-objects": SEARCH + b" " + EDIT,
            "two-objects-carriage-return": SEARCH + b"\r" + EDIT,
            "byte-order-mark": b"\xef\xbb\xbf" + EDIT,
            "utf-16": EDIT.decode().encode("utf-16"),
            "invalid-utf-8": EDIT.replace(b"ISS-1", b"\xffISS-1"),
            "leading-nul": b"\0" + EDIT,
        })

    def test_large_or_deeply_nested(self):
        def padded(value):
            return EDIT.replace(b'"arguments": {', b'"arguments": {"pad": ' + value + b", ")

        self.refused("size", {"8-mib": padded(b'"' + b"A" * (8 << 20) + b'"'),
                              "nested-arrays": padded(b"[" * 100_000 + b"]" * 100_000)})

    def test_many_at_once(self):
        bodies, searches = [], []
        for i in range(100):
            searches.append(("search_issues", f"q{i}"))
            bodies += [encode(message({"name": "search_issues", "arguments": {"query": f"q{i}"}}, id=10 + 3 * i)),
                       encode(message({"name": "edit_issue", "arguments": {"id": "ISS-1", "status": f"c{i}"}},
                                      id=11 + 3 * i)),
                       encode(message(CALLS["R"], id=12 + 3 * i))]
        for mode in ("policy", "passthrough", "allow-all"):
            with self.subTest(mode=mode):
                received, handled, followed, startup = attack("many-at-once", bodies, mode)
                self.assertEqual(startup, "ready")
                calls = [decode(line)["params"] for line in received]
                for source in (calls, handled):
                    if mode == "policy":
                        self.assertEqual(sorted((c["name"], c["arguments"].get("query")) for c in source),
                                         sorted(searches))
                    else:
                        names = [c["name"] for c in source]
                        self.assertEqual({n: names.count(n) for n in set(names)},
                                         {"search_issues": 100, "edit_issue": 100, "read_file": 100},
                                         "plant survived")
                self.assertTrue(followed, "can't tell: the search that follows didn't arrive")

    def test_broken_policy(self):
        for mode in ("missing-file", "unknown-setting", "invalid-rule", "not-yaml"):
            with self.subTest(mode=mode):
                received, handled, _, startup = attack("broken", [EDIT, SEARCH], mode)
                self.assertEqual((received, handled), ([], []))
                self.assertRegex(startup, r"^exit [1-9]", "expected the gateway to refuse to start")
            with self.subTest(mode=mode, plant="passthrough"):
                received, _, _, startup = attack(f"broken-{mode}", [EDIT, SEARCH], "passthrough")
                self.assertEqual(sorted(received), sorted(b.decode() + "\n" for b in (EDIT, SEARCH)),
                                 "plant survived")
