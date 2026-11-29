"""Unit tests for R49-T025 offline service-adapter routing."""

import unittest

from example import LocalServiceAdapter, route_with_adapter


class TestOfflineServiceAdapterRouting(unittest.TestCase):
    """Verify routing rules, priority logging, and injected offline adapter behavior."""

    def setUp(self) -> None:
        self.adapter = LocalServiceAdapter()

    def test_help_routes_to_support_via_adapter(self):
        res = route_with_adapter("help with tools", self.adapter)
        self.assertEqual(res.handler_name, "support")
        self.assertEqual(res.chosen_rule, "help_rule")
        self.assertEqual(res.adapter_output, "offline:support:help with tools")
        self.assertEqual(self.adapter.calls, [("support", "help with tools")])

    def test_calculate_routes_to_calculator_via_adapter(self):
        res = route_with_adapter("calculate 6 * 7", self.adapter)
        self.assertEqual(res.handler_name, "calculator")
        self.assertEqual(res.chosen_rule, "calculate_rule")
        self.assertEqual(res.adapter_output, "offline:calculator:calculate 6 * 7")
        self.assertEqual(self.adapter.calls, [("calculator", "calculate 6 * 7")])

    def test_unknown_routes_to_fallback_via_adapter(self):
        res = route_with_adapter("weather tomorrow", self.adapter)
        self.assertEqual(res.handler_name, "fallback")
        self.assertEqual(res.chosen_rule, "fallback_rule")
        self.assertEqual(res.adapter_output, "offline:fallback:weather tomorrow")

    def test_ambiguous_intent_logs_priority_rule(self):
        res = route_with_adapter("help calculate 2 + 2", self.adapter)
        self.assertTrue(res.ambiguous)
        self.assertEqual(res.matched_rules, ["calculate_rule", "help_rule"])
        self.assertEqual(res.chosen_rule, "calculate_rule")
        self.assertEqual(res.handler_name, "calculator")

    def test_custom_callable_adapter_injection(self):
        seen = []

        def custom_adapter(handler: str, text: str) -> str:
            seen.append((handler, text))
            return f"custom:{handler}"

        res = route_with_adapter("help me", custom_adapter)
        self.assertEqual(res.adapter_output, "custom:support")
        self.assertEqual(seen, [("support", "help me")])

    def test_invalid_request_type_fails_before_adapter_call(self):
        with self.assertRaises(TypeError):
            route_with_adapter(None, self.adapter)  # type: ignore[arg-type]
        self.assertEqual(self.adapter.calls, [])


if __name__ == "__main__":
    unittest.main()
