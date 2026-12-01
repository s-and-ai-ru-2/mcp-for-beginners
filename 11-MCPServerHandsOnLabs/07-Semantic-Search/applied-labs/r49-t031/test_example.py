"""Unit tests for R49-T031 capability negotiation boundary cases."""

import unittest

from example import CapabilitySession, negotiate_capabilities, run_fixture_cases


class TestCapabilityNegotiationBoundary(unittest.TestCase):
    def test_smallest_valid_single_shared_capability(self) -> None:
        session = CapabilitySession(
            client_caps=frozenset({"tools"}),
            server_caps=frozenset({"tools"}),
        )
        self.assertEqual(session.negotiated, frozenset({"tools"}))
        res = session.invoke("tools", "semantic_search", {"q": "running shoes"})
        self.assertEqual(res["status"], "ok")
        self.assertTrue(res["dispatched"])
        self.assertEqual(len(session.dispatch_log), 1)

    def test_contract_client_tools_resources_server_tools_prompts(self) -> None:
        session = CapabilitySession(
            client_caps=frozenset({"tools", "resources"}),
            server_caps=frozenset({"tools", "prompts"}),
        )
        self.assertEqual(session.negotiated, frozenset({"tools"}))

        ok_res = session.invoke("tools", "semantic_search")
        self.assertEqual(ok_res["status"], "ok")
        self.assertTrue(ok_res["dispatched"])

        # Boundary: 'resources' is declared by client but not server -> rejected before dispatch
        rej_res = session.invoke("resources", "read")
        self.assertEqual(rej_res["status"], "rejected")
        self.assertFalse(rej_res["dispatched"])
        self.assertEqual(len(session.dispatch_log), 1)

    def test_boundary_empty_intersection_rejects_all(self) -> None:
        negotiated = negotiate_capabilities({"resources"}, {"prompts"})
        self.assertEqual(negotiated, frozenset())

        session = CapabilitySession(
            client_caps=frozenset({"resources"}),
            server_caps=frozenset({"prompts"}),
        )
        res = session.invoke("resources", "read")
        self.assertEqual(res["status"], "rejected")
        self.assertFalse(res["dispatched"])
        self.assertEqual(session.dispatch_log, [])

    def test_invalid_empty_or_unknown_capability(self) -> None:
        session = CapabilitySession(
            client_caps=frozenset({"tools"}),
            server_caps=frozenset({"tools"}),
        )
        empty_res = session.invoke("", "noop")
        self.assertEqual(empty_res["status"], "invalid")
        self.assertFalse(empty_res["dispatched"])

        unknown_res = session.invoke("sampling", "create")
        self.assertEqual(unknown_res["status"], "rejected")
        self.assertFalse(unknown_res["dispatched"])
        self.assertEqual(session.dispatch_log, [])

    def test_fixture_summary_matches_expected_decisions(self) -> None:
        summary = run_fixture_cases()
        self.assertEqual(summary["primary_negotiated"], ["tools"])
        self.assertEqual(summary["primary_tools_call"]["status"], "ok")
        self.assertEqual(summary["primary_resources_rejected"]["status"], "rejected")
        self.assertFalse(summary["primary_resources_rejected"]["dispatched"])


if __name__ == "__main__":
    unittest.main()
