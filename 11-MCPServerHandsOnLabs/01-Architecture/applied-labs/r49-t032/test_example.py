"""Unit tests comparing direct capability gate vs. independent table (R49-T032)."""

import unittest

from example import (
    EXPECTED_RESULT_TABLE,
    ProtocolCapabilityGate,
    compare_approaches,
    independent_negotiate_and_check,
)


class TestCapabilityComparison(unittest.TestCase):
    def test_both_approaches_agree_with_expected_table(self) -> None:
        results = compare_approaches()
        self.assertEqual(len(results), len(EXPECTED_RESULT_TABLE))
        for item in results:
            with self.subTest(case=item["case"]):
                self.assertTrue(item["all_agree"], f"Mismatch in {item}")

    def test_rejected_resource_call_never_reaches_dispatch_log(self) -> None:
        gate = ProtocolCapabilityGate(
            client_caps=frozenset({"tools", "resources"}),
            server_caps=frozenset({"tools", "prompts"}),
        )
        self.assertEqual(gate.negotiated, frozenset({"tools"}))
        rejected = gate.dispatch("resources", "read_schema")
        self.assertFalse(rejected["allowed"])
        self.assertFalse(rejected["dispatched"])
        self.assertEqual(gate.dispatch_log, [])

        allowed = gate.dispatch("tools", "execute_sales_query")
        self.assertTrue(allowed["allowed"])
        self.assertEqual(gate.dispatch_log, ["tools:execute_sales_query"])

    def test_stateless_independent_calculation_matches_contract(self) -> None:
        res = independent_negotiate_and_check(
            ("tools", "resources"), ("tools", "prompts"), "resources"
        )
        self.assertEqual(res["negotiated"], ["tools"])
        self.assertFalse(res["allowed"])


if __name__ == "__main__":
    unittest.main()
