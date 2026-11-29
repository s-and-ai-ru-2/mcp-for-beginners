"""Boundary-case unit tests for R49-T022 typed tool dispatch."""

import json
import unittest

from example import TypedToolDispatcher


class TestTypedToolDispatchBoundaries(unittest.TestCase):
    """Test smallest valid, anchor, boundary, and invalid JSON tool calls."""

    def setUp(self) -> None:
        self.dispatcher = TypedToolDispatcher()

    def test_anchor_add_and_multiply(self):
        r1 = self.dispatcher.dispatch_json(json.dumps({"tool": "add", "arguments": {"a": 2, "b": 3}}))
        r2 = self.dispatcher.dispatch_json(
            json.dumps({"tool": "multiply", "arguments": {"a": 2, "b": 3}})
        )
        self.assertEqual(r1, {"ok": True, "tool": "add", "result": 5})
        self.assertEqual(r2, {"ok": True, "tool": "multiply", "result": 6})
        self.assertEqual(len(self.dispatcher.execution_log), 2)

    def test_smallest_valid_zero_boundaries(self):
        r1 = self.dispatcher.dispatch_json(json.dumps({"tool": "add", "arguments": {"a": 0, "b": 0}}))
        r2 = self.dispatcher.dispatch_json(
            json.dumps({"tool": "multiply", "arguments": {"a": 0, "b": 0}})
        )
        self.assertEqual(r1["result"], 0)
        self.assertEqual(r2["result"], 0)

    def test_negative_and_float_boundaries(self):
        r1 = self.dispatcher.dispatch_json(
            json.dumps({"tool": "add", "arguments": {"a": -1.5, "b": 1.5}})
        )
        r2 = self.dispatcher.dispatch_json(
            json.dumps({"tool": "multiply", "arguments": {"a": -2, "b": 3.5}})
        )
        self.assertEqual(r1["result"], 0.0)
        self.assertEqual(r2["result"], -7.0)

    def test_unknown_tool_returns_structured_error_without_execution(self):
        res = self.dispatcher.dispatch_json(
            json.dumps({"tool": "divide", "arguments": {"a": 2, "b": 3}})
        )
        self.assertFalse(res["ok"])
        self.assertEqual(res["error"]["code"], "UNKNOWN_TOOL")
        self.assertEqual(self.dispatcher.execution_log, [])

    def test_string_a_returns_structured_error_without_execution(self):
        res = self.dispatcher.dispatch_json(
            json.dumps({"tool": "add", "arguments": {"a": "2", "b": 3}})
        )
        self.assertFalse(res["ok"])
        self.assertEqual(res["error"]["code"], "INVALID_ARGUMENT_TYPE")
        self.assertEqual(self.dispatcher.execution_log, [])

    def test_bool_and_extra_argument_boundaries_rejected(self):
        r_bool = self.dispatcher.dispatch_json(
            json.dumps({"tool": "add", "arguments": {"a": True, "b": 1}})
        )
        r_extra = self.dispatcher.dispatch_json(
            json.dumps({"tool": "add", "arguments": {"a": 1, "b": 2, "c": 3}})
        )
        r_bad_json = self.dispatcher.dispatch_json("{bad json")
        self.assertEqual(r_bool["error"]["code"], "INVALID_ARGUMENT_TYPE")
        self.assertEqual(r_extra["error"]["code"], "INVALID_ARGUMENTS")
        self.assertEqual(r_bad_json["error"]["code"], "INVALID_JSON")
        self.assertEqual(self.dispatcher.execution_log, [])


if __name__ == "__main__":
    unittest.main()
