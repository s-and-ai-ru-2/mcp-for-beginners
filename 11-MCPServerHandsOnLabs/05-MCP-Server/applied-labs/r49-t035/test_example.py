"""Regression tests for R49-T035 typed tool dispatch and worked example."""

from __future__ import annotations

import unittest

from example import ToolDispatcher, run_worked_example


class TestTypedToolDispatch(unittest.TestCase):
    def test_worked_example_regression(self) -> None:
        out = run_worked_example()
        self.assertTrue(out["add"]["ok"])
        self.assertEqual(out["add"]["result"], 5)
        self.assertTrue(out["multiply"]["ok"])
        self.assertEqual(out["multiply"]["result"], 6)

        self.assertFalse(out["unknown_tool"]["ok"])
        self.assertEqual(out["unknown_tool"]["error"]["code"], "UNKNOWN_TOOL")

        self.assertFalse(out["string_a"]["ok"])
        self.assertEqual(out["string_a"]["error"]["code"], "INVALID_ARGUMENTS")

        # Only the two valid calls executed; failed calls never executed another tool
        self.assertEqual(out["executed_calls"], ["add", "multiply"])

    def test_failed_call_cannot_execute_any_tool(self) -> None:
        dispatcher = ToolDispatcher()
        bad_tool = dispatcher.dispatch_json('{"tool": "drop_table", "arguments": {"a": 1, "b": 2}}')
        bad_arg = dispatcher.dispatch_json('{"tool": "multiply", "arguments": {"a": "2", "b": 3}}')
        bad_bool = dispatcher.dispatch_json('{"tool": "add", "arguments": {"a": true, "b": 3}}')

        self.assertFalse(bad_tool["ok"])
        self.assertFalse(bad_arg["ok"])
        self.assertFalse(bad_bool["ok"])
        self.assertEqual(dispatcher.executed_calls, [])


if __name__ == "__main__":
    unittest.main()
