"""Unit tests comparing direct dispatcher vs independent reference table (R49-T023)."""

import unittest

from example import DirectToolDispatcher, REFERENCE_CASES


class TestCompareTwoApproaches(unittest.TestCase):
    """Compare DirectToolDispatcher against the explicit expected-result table."""

    def test_all_reference_cases_match_direct_dispatcher(self):
        for raw_json, expected_resp, expected_executed in REFERENCE_CASES:
            dispatcher = DirectToolDispatcher()
            actual = dispatcher.dispatch(raw_json)
            self.assertEqual(actual, expected_resp, f"Mismatch for input {raw_json}")
            self.assertEqual(dispatcher.executed, expected_executed)

    def test_failed_call_cannot_execute_another_tool(self):
        dispatcher = DirectToolDispatcher()
        bad = dispatcher.dispatch('{"tool": "unknown", "arguments": {"a": 2, "b": 3}}')
        bad_arg = dispatcher.dispatch('{"tool": "add", "arguments": {"a": "2", "b": 3}}')
        self.assertFalse(bad["ok"])
        self.assertFalse(bad_arg["ok"])
        self.assertEqual(dispatcher.executed, [])


if __name__ == "__main__":
    unittest.main()
