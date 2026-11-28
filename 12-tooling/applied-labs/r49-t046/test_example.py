"""
Unit Tests for Applied Lab R49-T046: Client-Configuration Validation & Secret Redaction
Student: Amrit Sagar (2601010026)
"""

import unittest
from example import (
    ValidationError,
    validate_and_summarize,
    validate_and_summarize_baseline,
    SecretRedactor,
    ServerConfigValidator,
)


class TestClientConfigValidation(unittest.TestCase):
    """Test suite verifying validation, secret redaction, and refactoring equivalence."""

    def setUp(self):
        self.valid_fixture = {
            "command": "python3",
            "args": ["-m", "mcp_server", "--port", "5000"],
            "env": {
                "AUTH_TOKEN": "super_secret_token_xyz987",
                "DATABASE_URL": "postgres://user:pass@localhost:5432/db",
                "ENV": "production",
            },
        }

    def test_valid_configuration_produces_redacted_summary(self):
        """A valid record produces a redacted summary without launching the process."""
        result = validate_and_summarize(self.valid_fixture)

        self.assertEqual(result["status"], "valid")
        self.assertEqual(result["command"], "python3")
        self.assertEqual(result["args"], ["-m", "mcp_server", "--port", "5000"])
        self.assertFalse(result["process_launched"])

        # Check environment keys are preserved
        self.assertEqual(
            set(result["env_keys"]),
            {"AUTH_TOKEN", "DATABASE_URL", "ENV"},
        )

        # Check values are redacted
        for key in result["env_keys"]:
            self.assertEqual(result["env"][key], "[REDACTED]")

        # Ensure raw secret values do not appear in values
        raw_values = [v for v in self.valid_fixture["env"].values()]
        for raw_secret in raw_values:
            self.assertNotIn(raw_secret, result["env"].values())

    def test_missing_command_fails(self):
        """Missing or empty command fails with ValidationError."""
        cases = [
            {},
            {"command": ""},
            {"command": "   "},
            {"command": None},
            {"args": ["--port", "8080"]},
        ]
        for config in cases:
            with self.subTest(config=config):
                with self.assertRaises(ValidationError):
                    validate_and_summarize(config)

    def test_single_string_args_fails(self):
        """A single string where an argument array is required fails with TypeError."""
        config = {
            "command": "npx",
            "args": "-y @modelcontextprotocol/server-memory",  # String instead of list
        }
        with self.assertRaises(TypeError) as ctx:
            validate_and_summarize(config)
        self.assertIn("array of strings, not a single string", str(ctx.exception))

    def test_invalid_args_element_type_fails(self):
        """Argument array containing non-string items fails with TypeError."""
        config = {
            "command": "node",
            "args": ["server.js", 8080],  # 8080 is int, not str
        }
        with self.assertRaises(TypeError) as ctx:
            validate_and_summarize(config)
        self.assertIn("must be a string", str(ctx.exception))

    def test_non_dict_config_fails(self):
        """Passing non-dictionary payload fails."""
        with self.assertRaises(ValidationError):
            validate_and_summarize("not a dict")  # type: ignore

    def test_invalid_env_type_fails(self):
        """Passing non-dictionary env fails with TypeError."""
        config = {
            "command": "python",
            "env": ["KEY=VAL"],
        }
        with self.assertRaises(TypeError):
            validate_and_summarize(config)

    def test_baseline_refactored_equivalence(self):
        """Prove before/after equivalence on the fixture between baseline and refactored code."""
        baseline_result = validate_and_summarize_baseline(self.valid_fixture)
        refactored_result = validate_and_summarize(self.valid_fixture)

        self.assertEqual(baseline_result, refactored_result)

    def test_minimal_valid_configuration(self):
        """Command only without args or env is valid."""
        minimal_config = {"command": "/usr/local/bin/mcp-server"}
        result = validate_and_summarize(minimal_config)

        self.assertEqual(result["status"], "valid")
        self.assertEqual(result["command"], "/usr/local/bin/mcp-server")
        self.assertEqual(result["args"], [])
        self.assertEqual(result["env_keys"], [])
        self.assertEqual(result["env"], {})
        self.assertFalse(result["process_launched"])


if __name__ == "__main__":
    unittest.main()
