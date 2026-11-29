"""Unit tests for R49-T024 invariant and intermediate state trace."""

import json
import unittest

from example import TracedToolDispatcher


class TestInvariantAndStateTrace(unittest.TestCase):
    """Verify intermediate step trace and state-to-output invariant."""

    def setUp(self) -> None:
        self.dispatcher = TracedToolDispatcher()

    def _assert_trace_invariant(self, response: dict) -> None:
        trace = response["trace"]
        self.assertGreaterEqual(len(trace), 1)
        if response["ok"]:
            self.assertEqual(
                [s["step"] for s in trace],
                ["parse_json", "check_allowlist", "validate_arguments", "execute_tool"],
            )
            self.assertTrue(all(s["status"] == "ok" for s in trace))
            self.assertEqual(response["executed_tools"], [response["tool"]])
            self.assertEqual(trace[-1]["result"], response["result"])
        else:
            self.assertEqual(trace[-1]["status"], "error")
            self.assertTrue(all(s["status"] == "ok" for s in trace[:-1]))
            self.assertEqual(response["executed_tools"], [])

    def test_add_and_multiply_state_traces(self):
        r1 = self.dispatcher.dispatch_with_trace(
            json.dumps({"tool": "add", "arguments": {"a": 2, "b": 3}})
        )
        r2 = self.dispatcher.dispatch_with_trace(
            json.dumps({"tool": "multiply", "arguments": {"a": 2, "b": 3}})
        )
        self.assertTrue(r1["ok"])
        self.assertEqual(r1["result"], 5)
        self._assert_trace_invariant(r1)

        self.assertTrue(r2["ok"])
        self.assertEqual(r2["result"], 6)
        self._assert_trace_invariant(r2)

    def test_unknown_tool_halts_at_allowlist_step(self):
        res = self.dispatcher.dispatch_with_trace(
            json.dumps({"tool": "exec", "arguments": {"a": 2, "b": 3}})
        )
        self.assertFalse(res["ok"])
        self.assertEqual(res["error_code"], "UNKNOWN_TOOL")
        self.assertEqual([s["step"] for s in res["trace"]], ["parse_json", "check_allowlist"])
        self._assert_trace_invariant(res)

    def test_string_argument_halts_at_validation_step(self):
        res = self.dispatcher.dispatch_with_trace(
            json.dumps({"tool": "add", "arguments": {"a": "2", "b": 3}})
        )
        self.assertFalse(res["ok"])
        self.assertEqual(res["error_code"], "INVALID_ARGUMENT_TYPE")
        self.assertEqual(
            [s["step"] for s in res["trace"]],
            ["parse_json", "check_allowlist", "validate_arguments"],
        )
        self._assert_trace_invariant(res)

    def test_invalid_json_halts_at_parse_step(self):
        res = self.dispatcher.dispatch_with_trace("{invalid")
        self.assertFalse(res["ok"])
        self.assertEqual([s["step"] for s in res["trace"]], ["parse_json"])
        self._assert_trace_invariant(res)


if __name__ == "__main__":
    unittest.main()
