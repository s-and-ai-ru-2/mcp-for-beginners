"""Unit tests for R49-T021 agent-component routing example."""

import unittest

from example import route_request


class TestAgentComponentRouting(unittest.TestCase):
    """Verify normal, ambiguous, boundary, and error routing cases."""

    def test_help_routes_to_support(self):
        rec = route_request("help with MCP tools")
        self.assertEqual(rec.handler_name, "support")
        self.assertEqual(rec.chosen_rule, "help_rule")
        self.assertFalse(rec.ambiguous)
        self.assertEqual(rec.output, "[support] Handled request: help with MCP tools")

    def test_calculate_routes_to_calculator(self):
        rec = route_request("calculate 2 + 3")
        self.assertEqual(rec.handler_name, "calculator")
        self.assertEqual(rec.chosen_rule, "calculate_rule")
        self.assertFalse(rec.ambiguous)
        self.assertEqual(rec.output, "[calculator] Evaluated request: calculate 2 + 3")

    def test_unknown_routes_to_fallback(self):
        rec = route_request("open the pod bay doors")
        self.assertEqual(rec.handler_name, "fallback")
        self.assertEqual(rec.chosen_rule, "fallback_rule")
        self.assertEqual(rec.matched_rules, [])
        self.assertFalse(rec.ambiguous)

    def test_empty_string_routes_to_fallback(self):
        rec = route_request("")
        self.assertEqual(rec.handler_name, "fallback")
        self.assertEqual(rec.chosen_rule, "fallback_rule")

    def test_ambiguous_intent_follows_documented_priority_and_logs_rule(self):
        rec = route_request("help me calculate 2 + 3")
        self.assertTrue(rec.ambiguous)
        self.assertEqual(rec.matched_rules, ["calculate_rule", "help_rule"])
        self.assertEqual(rec.chosen_rule, "calculate_rule")
        self.assertEqual(rec.handler_name, "calculator")

    def test_non_string_input_raises_type_error(self):
        with self.assertRaises(TypeError):
            route_request(123)  # type: ignore[arg-type]


if __name__ == "__main__":
    unittest.main()
