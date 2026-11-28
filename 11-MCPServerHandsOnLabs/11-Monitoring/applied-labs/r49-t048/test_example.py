"""
Unit Tests for Applied Lab R49-T048: Trace Aggregation & Evaluation Experiment
Student: Amrit Sagar (2601010026)
"""

import unittest
from example import TraceAggregator, run_evaluation_experiment


class TestTraceAggregator(unittest.TestCase):
    """Test suite covering trace aggregation, duration, error handling, incomplete traces, and privacy."""

    def setUp(self):
        self.standard_fixtures = [
            # Request A: Two tool calls, duration = 112 - 100 = 12ms
            {
                "request_id": "Request_A",
                "event": "request_start",
                "timestamp_ms": 100,
                "prompt": "What is 2+3?",  # Must be stripped/omitted in report
            },
            {
                "request_id": "Request_A",
                "event": "tool_call",
                "tool": "calculator",
                "tool_call_id": "call-1",
            },
            {
                "request_id": "Request_A",
                "event": "tool_call",
                "tool": "formatter",
                "tool_call_id": "call-2",
            },
            {
                "request_id": "Request_A",
                "event": "request_end",
                "timestamp_ms": 112,
            },

            # Request B: Fails
            {
                "request_id": "Request_B",
                "event": "request_start",
                "timestamp_ms": 200,
            },
            {
                "request_id": "Request_B",
                "event": "request_error",
                "error": "Backend upstream unreachable",
                "timestamp_ms": 208,
            },

            # Request C: Missing end event (incomplete trace)
            {
                "request_id": "Request_C",
                "event": "request_start",
                "timestamp_ms": 300,
            },
        ]

    def test_request_a_metrics(self):
        """Request A has two tool calls and duration 12ms."""
        report = TraceAggregator.aggregate(self.standard_fixtures)
        self.assertIn("Request_A", report)
        rec_a = report["Request_A"]

        self.assertEqual(rec_a["status"], "success")
        self.assertEqual(rec_a["tool_call_count"], 2)
        self.assertEqual(rec_a["duration_ms"], 12)

    def test_request_b_fails(self):
        """Request B fails with status == 'failed'."""
        report = TraceAggregator.aggregate(self.standard_fixtures)
        self.assertIn("Request_B", report)
        rec_b = report["Request_B"]

        self.assertEqual(rec_b["status"], "failed")

    def test_missing_end_event_is_incomplete_not_zero(self):
        """Missing end events are marked incomplete rather than assigned duration zero."""
        report = TraceAggregator.aggregate(self.standard_fixtures)
        self.assertIn("Request_C", report)
        rec_c = report["Request_C"]

        self.assertEqual(rec_c["status"], "incomplete")
        self.assertIsNone(rec_c["duration_ms"])
        self.assertNotEqual(rec_c["duration_ms"], 0)

    def test_prompt_privacy_no_leakage(self):
        """Prompt and user queries must not be included in the aggregated trace report."""
        report = TraceAggregator.aggregate(self.standard_fixtures)
        for req_id, rec in report.items():
            self.assertNotIn("prompt", rec)
            self.assertNotIn("query", rec)
            self.assertNotIn("What is 2+3?", str(rec))

    def test_evaluation_experiment_execution(self):
        """Evaluation experiment runs across 3 configurations and reports metrics."""
        results = run_evaluation_experiment()
        self.assertEqual(set(results.keys()), {"Small", "Medium", "Large"})

        for name, data in results.items():
            self.assertTrue(data["all_success"])
            self.assertEqual(data["expected_tool_count_per_req"], 2)
            self.assertGreater(data["total_events"], 0)
            self.assertGreater(data["elapsed_microseconds"], 0)


if __name__ == "__main__":
    unittest.main()
