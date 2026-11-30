import json
from pathlib import Path
import re
import subprocess
import sys
import unittest
from unittest.mock import Mock

from example import authenticate


class WorkedExampleTests(unittest.TestCase):
    def test_exact_documented_example(self):
        lab = Path(__file__).resolve().parent
        guide = (lab / "README.md").read_text(encoding="utf-8")
        documented, = re.findall(r"(?s)\x60\x60\x60json\n(.*?)\n\x60\x60\x60", guide)
        run = subprocess.run(
            [sys.executable, str(lab / "example.py")],
            capture_output=True,
            check=True,
            text=True,
        )
        result = json.loads(run.stdout)
        self.assertEqual(result, json.loads(documented))
        self.assertEqual(
            result,
            {
                "responses": [
                    {"status": "unauthenticated"},
                    {"status": "invalid"},
                    {"status": "authenticated", "subject": "fixture-learner"},
                ],
                "audit": ["missing_credential", "credential_rejected", "identity_verified"],
            },
        )
        for token in ("rejected-fixture", "accepted-fixture"):
            self.assertNotIn(token, run.stdout + run.stderr)

    def test_missing_and_malformed_credentials_skip_verification(self):
        for header, status, event in [
            (None, "unauthenticated", "missing_credential"),
            (" ", "unauthenticated", "missing_credential"),
            ("Bearer", "invalid", "malformed_credential"),
            ("Basic fake-value", "invalid", "malformed_credential"),
        ]:
            with self.subTest(header=header):
                verify, audit = Mock(), []
                self.assertEqual(
                    authenticate(header, verify, audit.append), {"status": status}
                )
                self.assertEqual(audit, [event])
                verify.assert_not_called()
