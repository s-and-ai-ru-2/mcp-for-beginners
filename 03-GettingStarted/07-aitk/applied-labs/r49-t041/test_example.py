import unittest
from unittest.mock import patch

from example import summarize_config


class ConfigurationTests(unittest.TestCase):
    def test_valid_config_preserves_boundaries_and_redacts(self):
        fixture = {
            "command": "python",
            "args": ["-m", "demo server"],
            "env": {"DEMO_TOKEN": "fake-local-value", "OTHER": ""},
        }
        with patch("subprocess.Popen") as launch:
            report = summarize_config(fixture)
        launch.assert_not_called()
        self.assertEqual(
            report,
            {
                "command": "python",
                "args": ["-m", "demo server"],
                "env": {"DEMO_TOKEN": "[redacted]", "OTHER": "[redacted]"},
            },
        )
        self.assertNotIn("fake-local-value", repr(report))
        self.assertEqual(fixture["env"]["DEMO_TOKEN"], "fake-local-value")

    def test_empty_args_and_optional_environment(self):
        self.assertEqual(
            summarize_config({"command": "python", "args": []}),
            {"command": "python", "args": [], "env": {}},
        )

    def test_missing_or_blank_command_fails(self):
        for config in ({"args": []}, {"command": " ", "args": []}):
            with self.subTest(config=config):
                with self.assertRaisesRegex(ValueError, "command"):
                    summarize_config(config)

    def test_string_args_and_invalid_environment_fail(self):
        for args in ("-m demo_server", ["-m", 1]):
            with self.subTest(args=args):
                with self.assertRaisesRegex(ValueError, "args"):
                    summarize_config({"command": "python", "args": args})
        for env in (["DEMO_TOKEN"], {"": "fake"}, {"DEMO_TOKEN": 1}):
            with self.subTest(env=env):
                with self.assertRaisesRegex(ValueError, "env"):
                    summarize_config({"command": "python", "args": [], "env": env})
