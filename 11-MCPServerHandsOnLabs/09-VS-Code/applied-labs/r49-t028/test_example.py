import json
from pathlib import Path
import re
import subprocess
import sys
import unittest
from unittest.mock import Mock

from example import dispatch_call, run_sequence


class TypedToolFailureRecoveryTests(unittest.TestCase):
    def test_exact_documented_example_and_lesson_agreement(self):
        lab_dir = Path(__file__).resolve().parent
        lab_readme = (lab_dir / "README.md").read_text(encoding="utf-8")
        lesson_readme = (lab_dir.parent.parent / "README.md").read_text(encoding="utf-8")

        lab_json_blocks = re.findall(r"(?s)```json\n(.*?)\n```", lab_readme)
        lesson_json_blocks = re.findall(r"(?s)```json\n(.*?)\n```", lesson_readme)
        self.assertTrue(lab_json_blocks, "Lab README must document expected JSON output.")
        self.assertTrue(lesson_json_blocks, "Lesson README must document expected JSON output.")

        run = subprocess.run(
            [sys.executable, str(lab_dir / "example.py")],
            capture_output=True,
            check=True,
            text=True,
        )
        actual = json.loads(run.stdout)
        self.assertEqual(actual, json.loads(lab_json_blocks[-1]))
        self.assertEqual(actual, json.loads(lesson_json_blocks[-1]))
        self.assertEqual(actual["executed_tools"], ["add", "multiply"])
        self.assertTrue(actual["recovered_after_failure"])
        self.assertEqual(actual["results"][0], {"ok": True, "tool": "add", "result": 5})
        self.assertEqual(actual["results"][1]["error"]["code"], "unknown_tool")
        self.assertEqual(actual["results"][2]["error"]["code"], "invalid_arguments")
        self.assertEqual(actual["results"][3]["error"]["code"], "invalid_arguments")
        self.assertIn("Missing required argument(s): b", actual["results"][3]["error"]["message"])
        self.assertEqual(actual["results"][4], {"ok": True, "tool": "multiply", "result": 6})

    def test_invalid_and_missing_data_isolated_then_recovery_succeeds(self):
        add_spy = Mock(side_effect=lambda a, b: a + b)
        mul_spy = Mock(side_effect=lambda a, b: a * b)
        registry = {"add": add_spy, "multiply": mul_spy}

        calls = [
            '{"tool": "delete_table", "arguments": {"a": 2, "b": 3}}',
            '{"tool": "add", "arguments": {"a": "2", "b": 3}}',
            '{"tool": "multiply", "arguments": {"a": 2}}',
            "{malformed",
            '{"tool": "multiply", "arguments": {"a": 2, "b": 3}}',
        ]
        summary = run_sequence(calls, registry=registry)

        self.assertEqual(summary["executed_tools"], ["multiply"])
        self.assertTrue(summary["recovered_after_failure"])
        self.assertEqual(summary["results"][0]["error"]["code"], "unknown_tool")
        self.assertEqual(summary["results"][1]["error"]["code"], "invalid_arguments")
        self.assertEqual(summary["results"][2]["error"]["code"], "invalid_arguments")
        self.assertEqual(summary["results"][3]["error"]["code"], "invalid_request")
        self.assertEqual(summary["results"][4], {"ok": True, "tool": "multiply", "result": 6})
        add_spy.assert_not_called()
        mul_spy.assert_called_once_with(2, 3)

    def test_boundary_cases(self):
        self.assertEqual(
            dispatch_call('{"tool": "add", "arguments": {"a": 0, "b": 0}}'),
            {"ok": True, "tool": "add", "result": 0},
        )
        self.assertEqual(
            dispatch_call('{"tool": "add", "arguments": {"a": -2, "b": 3}}'),
            {"ok": True, "tool": "add", "result": 1},
        )
        self.assertEqual(
            dispatch_call('{"tool": "multiply", "arguments": {"a": 2.5, "b": 4}}'),
            {"ok": True, "tool": "multiply", "result": 10.0},
        )
        bool_err = dispatch_call('{"tool": "add", "arguments": {"a": true, "b": 3}}')
        self.assertFalse(bool_err["ok"])
        self.assertEqual(bool_err["error"]["code"], "invalid_arguments")

        extra_err = dispatch_call('{"tool": "add", "arguments": {"a": 2, "b": 3, "c": 4}}')
        self.assertFalse(extra_err["ok"])
        self.assertIn("Unexpected argument(s): c", extra_err["error"]["message"])


if __name__ == "__main__":
    unittest.main()
