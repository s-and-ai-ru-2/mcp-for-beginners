import unittest
from example import (
    FIXTURE_EVENTS,
    aggregate_traces_baseline,
    aggregate_traces,
    TraceSummarizer,
)


class TraceAggregationTests(unittest.TestCase):
    def test_fixture_contract_and_values(self):
        result = aggregate_traces(FIXTURE_EVENTS)

        # Request A: 2 tool calls, duration 12ms, success
        self.assertIn("req-A", result)
        self.assertEqual(result["req-A"]["duration_ms"], 12)
        self.assertEqual(result["req-A"]["tool_call_count"], 2)
        self.assertEqual(result["req-A"]["status"], "success")
        self.assertFalse(result["req-A"]["incomplete"])

        # Request B: fails
        self.assertIn("req-B", result)
        self.assertEqual(result["req-B"]["duration_ms"], 10)
        self.assertEqual(result["req-B"]["tool_call_count"], 1)
        self.assertEqual(result["req-B"]["status"], "error")
        self.assertFalse(result["req-B"]["incomplete"])

        # Request C: missing end event marked incomplete rather than assigned duration 0
        self.assertIn("req-C", result)
        self.assertIsNone(result["req-C"]["duration_ms"])
        self.assertNotEqual(result["req-C"]["duration_ms"], 0)
        self.assertEqual(result["req-C"]["tool_call_count"], 1)
        self.assertEqual(result["req-C"]["status"], "incomplete")
        self.assertTrue(result["req-C"]["incomplete"])

    def test_no_prompt_contents_in_output(self):
        result = aggregate_traces(FIXTURE_EVENTS)
        serialized = repr(result).lower()
        self.assertNotIn("prompt", serialized)
        self.assertNotIn("tokyo", serialized)
        self.assertNotIn("query", serialized)
        self.assertNotIn("unfinished", serialized)

    def test_refactoring_equivalence(self):
        """Proves before/after equivalence on the fixture between baseline and refactored logic."""
        baseline = aggregate_traces_baseline(FIXTURE_EVENTS)
        refactored = aggregate_traces(FIXTURE_EVENTS)
        self.assertEqual(baseline, refactored)

    def test_empty_events_and_no_tool_calls(self):
        self.assertEqual(aggregate_traces([]), {})

        single_start_end = [
            {"request_id": "req-Z", "event": "start", "timestamp_ms": 100},
            {"request_id": "req-Z", "event": "end", "timestamp_ms": 105, "status": "success"},
        ]
        res = aggregate_traces(single_start_end)
        self.assertEqual(
            res["req-Z"],
            {"duration_ms": 5, "tool_call_count": 0, "status": "success", "incomplete": False},
        )


if __name__ == "__main__":
    unittest.main()
