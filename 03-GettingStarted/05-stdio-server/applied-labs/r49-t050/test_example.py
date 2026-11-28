"""
Unit Tests for Applied Lab R49-T050: Newline-Delimited Framing & Stream Separation
Student: Amrit Sagar (2601010026)
"""

import json
import unittest
from example import (
    StdioMessageFramer,
    check_q1_prediction,
    check_q2_diagnosis,
    check_q3_boundary_policy,
)


class TestStdioMessageFramer(unittest.TestCase):
    """Test suite covering framing, two-line extraction, malformed JSON handling, and scenario questions."""

    def setUp(self):
        self.framer = StdioMessageFramer()

    def test_two_complete_lines_yield_two_messages(self):
        """Two complete lines yield two messages and preserve request IDs."""
        stream = (
            '{"jsonrpc": "2.0", "id": "req-1", "method": "initialize"}\n'
            '{"jsonrpc": "2.0", "id": "req-2", "method": "tools/list"}\n'
        )
        messages = self.framer.process_stream(stream)

        self.assertEqual(len(messages), 2)
        self.assertEqual(messages[0]["id"], "req-1")
        self.assertEqual(messages[1]["id"], "req-2")

        # Verify stdout responses
        stdout_content = self.framer.stdout.getvalue().strip().split("\n")
        self.assertEqual(len(stdout_content), 2)
        resp1 = json.loads(stdout_content[0])
        resp2 = json.loads(stdout_content[1])
        self.assertEqual(resp1["id"], "req-1")
        self.assertEqual(resp2["id"], "req-2")

        # Stderr must be completely empty on normal messages
        self.assertEqual(self.framer.stderr.getvalue(), "")

    def test_malformed_json_emits_error_and_writes_diagnostic_to_stderr(self):
        """Malformed JSON yields structured parse failure on stdout and writes diagnostic to stderr."""
        bad_stream = '{"invalid_json": true, missing_brace\n'
        messages = self.framer.process_stream(bad_stream)

        # No valid message
        self.assertEqual(len(messages), 0)

        # Diagnostic written to stderr
        stderr_val = self.framer.stderr.getvalue()
        self.assertIn("[DIAGNOSTIC]", stderr_val)
        self.assertIn("JSON parse failure", stderr_val)

        # Structured parse error written to stdout
        stdout_val = self.framer.stdout.getvalue().strip()
        resp = json.loads(stdout_val)
        self.assertEqual(resp["error"]["code"], -32700)
        self.assertIn("Parse error", resp["error"]["message"])

    def test_applied_question_checks(self):
        """Executable checks for Q1, Q2, and Q3 all succeed."""
        self.assertTrue(check_q1_prediction(), "Q1 output prediction check failed")
        self.assertTrue(check_q2_diagnosis(), "Q2 diagnosis check failed")
        self.assertTrue(check_q3_boundary_policy(), "Q3 boundary policy check failed")

    def test_blank_lines_ignored(self):
        """Empty or blank lines between messages do not trigger parse errors."""
        stream = (
            '{"id": 1, "method": "ping"}\n'
            '\n'
            '   \n'
            '{"id": 2, "method": "ping"}\n'
        )
        msgs = self.framer.process_stream(stream)
        self.assertEqual(len(msgs), 2)
        self.assertEqual(self.framer.stderr.getvalue(), "")


if __name__ == "__main__":
    unittest.main()
