"""Unit tests for R49-T033 authentication boundary, state trace, and redaction."""

from __future__ import annotations

import json
import unittest

from example import authenticate_request, run_fixture_cases


class TestAuthBoundaryInvariant(unittest.TestCase):
    def test_missing_token_short_circuits_before_verifier(self) -> None:
        called = False

        def spy_verifier(_token: str) -> str | None:
            nonlocal called
            called = True
            return "should-not-run"

        res = authenticate_request(None, verifier=spy_verifier)
        self.assertFalse(called)
        self.assertEqual(res["status"], "unauthenticated")
        self.assertIsNone(res["subject"])
        self.assertFalse(res["trace"][0]["header_present"])
        self.assertEqual(res["trace"][-1]["status"], "unauthenticated")

    def test_unknown_token_returns_invalid_and_redacts_secret(self) -> None:
        secret = "super-secret-unknown-token-999"
        res = authenticate_request(f"Bearer {secret}")
        self.assertEqual(res["status"], "invalid")
        self.assertIsNone(res["subject"])
        self.assertTrue(res["trace"][1]["verifier_called"])
        self.assertFalse(res["trace"][1]["verifier_matched"])
        self.assertNotIn(secret, json.dumps(res))

    def test_known_token_returns_subject_and_redacts_secret(self) -> None:
        secret = "fixture-accepted-token"
        res = authenticate_request(f"Bearer {secret}")
        self.assertEqual(res["status"], "authenticated")
        self.assertEqual(res["subject"], "learner-2601010213")
        self.assertTrue(res["trace"][1]["verifier_matched"])
        self.assertNotIn(secret, json.dumps(res))

    def test_state_trace_invariant_links_steps_to_final_output(self) -> None:
        cases = run_fixture_cases()
        for name, res in cases.items():
            with self.subTest(case=name):
                final_step = res["trace"][-1]
                self.assertEqual(final_step["step"], "finalize")
                self.assertEqual(final_step["status"], res["status"])
                self.assertEqual(final_step["subject"], res["subject"])


if __name__ == "__main__":
    unittest.main()
