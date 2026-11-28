"""
Unit Tests for Applied Lab R49-T047: Typed Tool Dispatch & Error Recovery
Student: Amrit Sagar (2601010026)
"""

import unittest
from example import ToolDispatcher, execute_tool_call


class TestToolDispatcher(unittest.TestCase):
    """Test suite covering typed tool dispatch, allowlisting, error responses, and recovery."""

    def setUp(self):
        self.dispatcher = ToolDispatcher()

    def test_add_valid_numbers(self):
        """add(2, 3) -> 5 with structured success response."""
        res = self.dispatcher.dispatch({"tool": "add", "arguments": {"a": 2, "b": 3}})
        self.assertEqual(res["status"], "success")
        self.assertEqual(res["tool"], "add")
        self.assertEqual(res["result"], 5)

    def test_multiply_valid_numbers(self):
        """multiply(2, 3) -> 6 with structured success response."""
        res = self.dispatcher.dispatch({"tool": "multiply", "arguments": {"a": 2, "b": 3}})
        self.assertEqual(res["status"], "success")
        self.assertEqual(res["tool"], "multiply")
        self.assertEqual(res["result"], 6)

    def test_unknown_tool_fails_with_structured_error(self):
        """Unknown tool returns structured error and does not execute."""
        res = self.dispatcher.dispatch({"tool": "divide", "arguments": {"a": 10, "b": 2}})
        self.assertEqual(res["status"], "error")
        self.assertEqual(res["tool"], "divide")
        self.assertEqual(res["error"]["code"], "UNKNOWN_TOOL")
        self.assertIn("not in the allowlist", res["error"]["message"])

    def test_string_argument_fails_with_structured_error(self):
        """String argument 'a' returns structured error."""
        res = self.dispatcher.dispatch({"tool": "add", "arguments": {"a": "2", "b": 3}})
        self.assertEqual(res["status"], "error")
        self.assertEqual(res["tool"], "add")
        self.assertEqual(res["error"]["code"], "TYPE_MISMATCH")
        self.assertIn("must be numeric", res["error"]["message"])

    def test_missing_argument_fails(self):
        """Missing parameter 'b' returns structured error."""
        res = self.dispatcher.dispatch({"tool": "add", "arguments": {"a": 2}})
        self.assertEqual(res["status"], "error")
        self.assertEqual(res["error"]["code"], "MISSING_ARGUMENT")

    def test_boolean_argument_rejected(self):
        """Boolean values (True/False) are strictly rejected to avoid boolean-as-int coercion."""
        res = self.dispatcher.dispatch({"tool": "add", "arguments": {"a": True, "b": 3}})
        self.assertEqual(res["status"], "error")
        self.assertEqual(res["error"]["code"], "TYPE_MISMATCH")

    def test_failed_call_cannot_execute_another_tool(self):
        """A failed call halts and never executes another tool or triggers fallbacks."""
        # Initial history length
        self.assertEqual(len(self.dispatcher.call_history), 0)

        # Execute invalid call
        res = self.dispatcher.dispatch({"tool": "unknown_tool", "arguments": {"a": 1, "b": 2}})
        self.assertEqual(res["status"], "error")

        # History confirms no tool was executed
        last_entry = self.dispatcher.call_history[-1]
        self.assertFalse(last_entry["executed"])
        self.assertNotIn("result", res)

    def test_error_and_recovery_cycle(self):
        """Exercise invalid data case, explain error, and demonstrate recovery on subsequent valid call."""
        # 1. Invalid call: string 'a'
        err_res = self.dispatcher.dispatch({"tool": "add", "arguments": {"a": "invalid_num", "b": 10}})
        self.assertEqual(err_res["status"], "error")
        self.assertEqual(err_res["error"]["code"], "TYPE_MISMATCH")
        self.assertFalse(self.dispatcher.call_history[-1]["executed"])

        # 2. Recovery on next valid call
        recovery_res = self.dispatcher.dispatch({"tool": "add", "arguments": {"a": 5, "b": 10}})
        self.assertEqual(recovery_res["status"], "success")
        self.assertEqual(recovery_res["result"], 15)
        self.assertTrue(self.dispatcher.call_history[-1]["executed"])

    def test_float_support(self):
        """Floating point numbers are supported."""
        res = self.dispatcher.dispatch({"tool": "multiply", "arguments": {"a": 2.5, "b": 4.0}})
        self.assertEqual(res["status"], "success")
        self.assertAlmostEqual(res["result"], 10.0)


if __name__ == "__main__":
    unittest.main()
