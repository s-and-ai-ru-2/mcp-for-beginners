import unittest
from unittest.mock import Mock

from example import authenticate


class AuthenticationTraceTests(unittest.TestCase):
    def test_trace_invariant_and_returned_identity(self):
        cases = [
            (None, "unauthenticated", "header_missing", "verification_skipped", None),
            (" ", "unauthenticated", "header_missing", "verification_skipped", None),
            ("Basic fake-value", "invalid", "header_invalid", "verification_skipped", None),
            ("Bearer", "invalid", "header_invalid", "verification_skipped", None),
            ("Bearer unknown-demo-token", "invalid",
             "bearer_parsed", "verifier_rejected", "unknown-demo-token"),
            ("bearer known-demo-token", "authenticated",
             "bearer_parsed", "verifier_accepted", "known-demo-token"),
        ]
        for header, status, parsed, verification, token in cases:
            with self.subTest(header=header):
                verify = Mock(side_effect={"known-demo-token": "demo-learner"}.get)
                result = authenticate(header, verify)
                self.assertEqual(result["status"], status)
                self.assertEqual(result["trace"], [parsed, verification, status])
                self.assertEqual("subject" in result, verification == "verifier_accepted")
                if token is None:
                    verify.assert_not_called()
                else:
                    verify.assert_called_once_with(token)
                    self.assertNotIn(token, repr(result))
                if verification == "verifier_accepted":
                    self.assertEqual(result["subject"], "demo-learner")
