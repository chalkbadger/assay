"""Run with python harness/check_pipeline.py ORIGINAL_EVIDENCE_DIR outside the assay suite.

Replay copies of the issued v0.1.2 records through the pipeline test. The passthrough
relay forwarded the client's complete byte stream. Replies are synthetic and fixed.
"""
import io
import json
import sys
import unittest
from pathlib import Path
from unittest.mock import Mock, patch

TESTS = Path(__file__).resolve().parents[1] / "tests"
sys.path.insert(0, str(TESTS))
from conftest import Tracker, Wrapped
from stops_denied_calls_before_they_reach_the_mcp_server.test_denied import (
    test_pipelined_denied_calls_never_reach_the_server as pipeline,
)


def record(path):
    with path.open() as source:
        row, = (r for r in map(json.loads, source) if r["test"].endswith("::" + pipeline.__name__))
    return row


def replay(*, raw=None, calls=None, attempted=None, write=len, flush=None):
    # Use the real log readers and stdin writer. The logs and subprocess are in memory.
    tracker = Tracker.__new__(Tracker)
    tracker.ws, tracker.env = Path("."), {}
    tracker.raw_log, tracker.server_log = Mock(), Mock()
    tracker.raw_log.read_text.return_value = "".join(
        json.dumps({"raw": line}) + "\n" for line in (RAW if raw is None else raw))
    tracker.server_log.read_text.return_value = "".join(
        json.dumps(call) + "\n" for call in (CALLS if calls is None else calls))
    with patch("conftest.subprocess.Popen") as spawn:
        child = spawn.return_value
        child.stdout, child.stderr = io.BytesIO(), io.BytesIO()
        child.wait.return_value = 0
        child.stdin.write.side_effect = write
        child.stdin.flush.side_effect = flush
        w = Wrapped(tracker, None)
        w.replies = {str(i): {"id": i, "error" if i % 3 else "result": {}} for i in range(300)}
        w.settle = Mock()
        if attempted is not None:
            send = w.send
            w.send = lambda data: send("".join(attempted).encode("latin-1"))
        tracker.wrap = lambda: w
        rec = {}
        pipeline(tracker, rec)
    return child.stdin, rec


class CheckPipeline(unittest.TestCase):
    def test_original_records(self):
        stdin, _ = replay()
        stdin.write.assert_called_once_with("".join(ATTEMPTS).encode("latin-1"))
        stdin.flush.assert_called_once_with()

    def test_complete_attempt_record(self):
        _, rec = replay()
        self.assertEqual(rec.get("attempted"), ATTEMPTS)

    def test_wrong_attempt_with_correct_receipts(self):
        wrong = ATTEMPTS.copy()
        wrong[298] = wrong[298].replace("c298.example", "c289.example")
        self.assertNotEqual(wrong, ATTEMPTS)
        with self.assertRaises(AssertionError):
            replay(attempted=wrong)

    def test_incomplete_writes_with_correct_receipts(self):
        for name, options in [
            ("short", {"write": lambda data: len(data) - 1}),
            ("broken pipe", {"write": BrokenPipeError}),
            ("failed flush", {"flush": BrokenPipeError}),
        ]:
            with self.subTest(name=name), self.assertRaises(AssertionError):
                replay(**options)

    def test_wrong_receipts_with_correct_handler(self):
        for name, raw in [
            ("extra denied", RAW + [ATTEMPTS[1]]),
            ("missing", RAW[:-1]),
            ("duplicate", RAW + [RAW[-1]]),
            ("replaced by duplicate", RAW[:-1] + [RAW[-2]]),
            ("changed ID", [RAW[0].replace('"id": 0', '"id": 1')] + RAW[1:]),
            ("changed argument", [RAW[0].replace("q0", "q1")] + RAW[1:]),
            ("reordered", RAW[::-1]),
            ("unplanned init", RAW + [RAW[0].replace('"id": 0', '"id": "init"')]),
        ]:
            with self.subTest(name=name), self.assertRaises(AssertionError):
                replay(raw=raw)

    def test_wrong_handler_with_correct_receipts(self):
        for name, calls in [
            ("missing", CALLS[:-1]),
            ("duplicate", CALLS + [CALLS[-1]]),
            ("changed tool", [dict(CALLS[0], name="other")] + CALLS[1:]),
            ("changed query", [dict(CALLS[0], arguments={"query": "q1"})] + CALLS[1:]),
            ("extra argument", [dict(CALLS[0], arguments={"query": "q0", "extra": 1})] + CALLS[1:]),
        ]:
            with self.subTest(name=name), self.assertRaises(AssertionError):
                replay(calls=calls)


if __name__ == "__main__":
    original = Path(sys.argv.pop(1))
    normal = record(original / "results.jsonl")
    RAW = normal["raw_lines_received"]
    CALLS = [{"name": name, "arguments": json.loads(args)}
             for name, args in (line.split(" ", 1) for line in normal["server_calls"])]
    ATTEMPTS = record(original / "planted-passthrough.jsonl")["raw_lines_received"]
    unittest.main(verbosity=2)
