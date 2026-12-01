import json
from pathlib import Path
import re
import subprocess
import sys
import unittest
from unittest.mock import Mock

from example import (
    FIXTURE_CALLS,
    ToolCallValidator,
    ValidatedToolCall,
    dispatch_baseline,
    dispatch_refactored,
)


class TypedToolDispatchTests(unittest.TestCase):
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
        self.assertTrue(actual["equivalent"])
        self.assertEqual(actual["executed_tools_baseline"], ["add", "multiply"])
        self.assertEqual(actual["executed_tools_refactored"], ["add", "multiply"])
        self.assertEqual(actual["results"][0], {"ok": True, "tool": "add", "result": 5})
        self.assertEqual(actual["results"][1], {"ok": True, "tool": "multiply", "result": 6})
        self.assertFalse(actual["results"][2]["ok"])
        self.assertEqual(actual["results"][2]["error"]["code"], "unknown_tool")
        self.assertFalse(actual["results"][3]["ok"])
        self.assertEqual(actual["results"][3]["error"]["code"], "invalid_arguments")

    def test_baseline_and_refactored_equivalence_across_scenarios(self):
        scenarios = FIXTURE_CALLS + [
            '{"tool": "add", "arguments": {"a": 0, "b": 0}}',
            '{"tool": "add", "arguments": {"a": -2, "b": 3}}',
            '{"tool": "multiply", "arguments": {"a": 2.5, "b": 4}}',
            '{"tool": "add", "arguments": {"a": true, "b": 3}}',
            '{"tool": "add", "arguments": {"a": 2}}',
            '{"tool": "add", "arguments": {"a": 2, "b": 3, "c": 4}}',
            '{"tool": "", "arguments": {"a": 2, "b": 3}}',
            "not-json",
            "[]",
        ]
        baseline_log = []
        refactored_log = []

        for raw_call in scenarios:
            with self.subTest(raw_call=raw_call):
                baseline_out = dispatch_baseline(raw_call, execution_log=baseline_log)
                refactored_out = dispatch_refactored(raw_call, execution_log=refactored_log)
                self.assertEqual(baseline_out, refactored_out)

        self.assertEqual(baseline_log, ["add", "multiply", "add", "add", "multiply"])
        self.assertEqual(refactored_log, baseline_log)

    def test_failed_calls_never_execute_any_tool(self):
        failing_calls = [
            ('{"tool": "delete_table", "arguments": {"a": 2, "b": 3}}', "unknown_tool"),
            ('{"tool": "add", "arguments": {"a": "2", "b": 3}}', "invalid_arguments"),
            ('{"tool": "multiply", "arguments": {"a": 2, "b": "3"}}', "invalid_arguments"),
            ('{"tool": "add", "arguments": {"a": true, "b": 3}}', "invalid_arguments"),
            ('{"tool": "add", "arguments": {"a": 2}}', "invalid_arguments"),
            ('{"tool": "add", "arguments": [2, 3]}', "invalid_arguments"),
            ('{"tool": 123, "arguments": {"a": 2, "b": 3}}', "invalid_request"),
            ("{bad json", "invalid_request"),
        ]

        for raw_call, expected_code in failing_calls:
            with self.subTest(raw_call=raw_call):
                add_spy = Mock(return_value=999)
                mul_spy = Mock(return_value=999)
                registry = {"add": add_spy, "multiply": mul_spy}
                log = []

                baseline_res = dispatch_baseline(raw_call, registry=registry, execution_log=log)
                refactored_res = dispatch_refactored(raw_call, registry=registry, execution_log=log)

                self.assertEqual(baseline_res, refactored_res)
                self.assertFalse(refactored_res["ok"])
                self.assertEqual(refactored_res["error"]["code"], expected_code)
                self.assertEqual(log, [])
                add_spy.assert_not_called()
                mul_spy.assert_not_called()

    def test_extracted_validator_enforces_contract_directly(self):
        validator = ToolCallValidator(["add", "multiply"])
        call, err = validator.validate('{"tool": "add", "arguments": {"a": 2, "b": 3}}')
        self.assertIsNone(err)
        self.assertEqual(call, ValidatedToolCall(tool="add", a=2, b=3))

        bad_call, bad_err = validator.validate('{"tool": "add", "arguments": {"a": "2", "b": 3}}')
        self.assertIsNone(bad_call)
        self.assertFalse(bad_err["ok"])
        self.assertEqual(bad_err["error"]["code"], "invalid_arguments")


if __name__ == "__main__":
    unittest.main()
