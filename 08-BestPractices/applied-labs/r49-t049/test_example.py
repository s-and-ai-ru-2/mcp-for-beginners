"""
Unit Tests for Applied Lab R49-T049: Typed Tool Dispatch & Boundary Cases
Student: Amrit Sagar (2601010026)
"""

import math
import unittest
from example import BoundedToolDispatcher


class TestBoundedToolDispatcher(unittest.TestCase):
    """Test suite covering typed dispatch, boundary values, smallest valid inputs, and error decisions."""

    def setUp(self):
        self.dispatcher = BoundedToolDispatcher()

    def test_standard_add_and_multiply(self):
        """add(2, 3) -> 5 and multiply(2, 3) -> 6."""
        res_add = self.dispatcher.dispatch({"tool": "add", "arguments": {"a": 2, "b": 3}})
        self.assertEqual(res_add["status"], "success")
        self.assertEqual(res_add["result"], 5)

        res_mul = self.dispatcher.dispatch({"tool": "multiply", "arguments": {"a": 2, "b": 3}})
        self.assertEqual(res_mul["status"], "success")
        self.assertEqual(res_mul["result"], 6)

    def test_unknown_tool_structured_error(self):
        """Unknown tool returns structured error."""
        res = self.dispatcher.dispatch({"tool": "subtract", "arguments": {"a": 5, "b": 2}})
        self.assertEqual(res["status"], "error")
        self.assertEqual(res["error"]["code"], "UNKNOWN_TOOL")
        self.assertIn("boundary_decision", res["error"])

    def test_string_argument_structured_error(self):
        """String argument 'a' returns structured error."""
        res = self.dispatcher.dispatch({"tool": "add", "arguments": {"a": "2", "b": 3}})
        self.assertEqual(res["status"], "error")
        self.assertEqual(res["error"]["code"], "TYPE_MISMATCH")
        self.assertIn("boundary_decision", res["error"])

    def test_failed_call_cannot_execute_another_tool(self):
        """A failed call halts immediately and does not append to executed_tools."""
        self.assertEqual(len(self.dispatcher.executed_tools), 0)
        res = self.dispatcher.dispatch({"tool": "unknown", "arguments": {"a": 1, "b": 2}})
        self.assertEqual(res["status"], "error")
        self.assertEqual(len(self.dispatcher.executed_tools), 0)

    def test_smallest_valid_boundary_cases(self):
        """Zero and negative boundary values are correctly computed."""
        # Zero + Zero
        res_zero = self.dispatcher.dispatch({"tool": "add", "arguments": {"a": 0, "b": 0}})
        self.assertEqual(res_zero["status"], "success")
        self.assertEqual(res_zero["result"], 0)

        # Negative numbers
        res_neg = self.dispatcher.dispatch({"tool": "multiply", "arguments": {"a": -5, "b": 4}})
        self.assertEqual(res_neg["status"], "success")
        self.assertEqual(res_neg["result"], -20)

        # Small float boundary
        res_float = self.dispatcher.dispatch({"tool": "add", "arguments": {"a": 1e-6, "b": 2e-6}})
        self.assertEqual(res_float["status"], "success")
        self.assertAlmostEqual(res_float["result"], 3e-6)

    def test_boolean_rejection_boundary_decision(self):
        """Booleans (True/False) are rejected at the boundary."""
        res = self.dispatcher.dispatch({"tool": "add", "arguments": {"a": True, "b": 10}})
        self.assertEqual(res["status"], "error")
        self.assertEqual(res["error"]["code"], "BOOLEAN_NOT_PERMITTED")

    def test_non_finite_rejection_boundary_decision(self):
        """NaN and Infinity are rejected to maintain JSON RFC 8259 compliance."""
        res_nan = self.dispatcher.dispatch({"tool": "add", "arguments": {"a": float("nan"), "b": 1}})
        self.assertEqual(res_nan["status"], "error")
        self.assertEqual(res_nan["error"]["code"], "NON_FINITE_NUMERIC")

        res_inf = self.dispatcher.dispatch({"tool": "multiply", "arguments": {"a": float("inf"), "b": 1}})
        self.assertEqual(res_inf["status"], "error")
        self.assertEqual(res_inf["error"]["code"], "NON_FINITE_NUMERIC")


if __name__ == "__main__":
    unittest.main()
