import json
from pathlib import Path
import re
import subprocess
import sys
import unittest
from unittest.mock import Mock

from example import CONFIGURATIONS, dispatch_with_config, evaluate_configuration


class EvaluationExperimentTests(unittest.TestCase):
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

        self.assertEqual(actual["contract_executed_tools"], ["add", "multiply"])
        self.assertEqual(actual["contract_results"][0], {"ok": True, "tool": "add", "result": 5})
        self.assertEqual(actual["contract_results"][1], {"ok": True, "tool": "multiply", "result": 6})
        self.assertEqual(actual["contract_results"][2]["error"]["code"], "unknown_tool")
        self.assertEqual(actual["contract_results"][3]["error"]["code"], "invalid_arguments")

    def test_three_controlled_configurations_trade_offs(self):
        summaries = [evaluate_configuration(cfg) for cfg in CONFIGURATIONS]
        self.assertEqual(len(summaries), 3)

        strict, permissive, add_only = summaries
        self.assertEqual(strict["config"], "strict_allowlist_and_schema")
        self.assertEqual(strict["contract_pass_rate"], 1.0)
        self.assertEqual(strict["unwanted_executions"], 0)
        self.assertEqual(strict["false_rejections"], 0)

        self.assertEqual(permissive["config"], "permissive_coercion_with_allowlist")
        self.assertEqual(permissive["contract_pass_rate"], 0.5)
        self.assertEqual(permissive["unwanted_executions"], 3)

        self.assertEqual(add_only["config"], "add_only_minimal_allowlist")
        self.assertEqual(add_only["unwanted_executions"], 0)
        self.assertEqual(add_only["false_rejections"], 1)
        self.assertLess(add_only["contract_pass_rate"], strict["contract_pass_rate"])

    def test_failed_calls_never_execute_handlers_and_boundaries(self):
        strict_cfg = CONFIGURATIONS[0]
        add_spy = Mock(return_value=999)
        mul_spy = Mock(return_value=999)
        registry = {"add": add_spy, "multiply": mul_spy}
        log = []

        for raw_call, expected_code in [
            ('{"tool": "delete_table", "arguments": {"a": 2, "b": 3}}', "unknown_tool"),
            ('{"tool": "add", "arguments": {"a": "2", "b": 3}}', "invalid_arguments"),
            ('{"tool": "add", "arguments": {"a": true, "b": 3}}', "invalid_arguments"),
            ('{"tool": "add", "arguments": {"a": 2}}', "invalid_arguments"),
            ("{bad", "invalid_request"),
        ]:
            with self.subTest(raw_call=raw_call):
                res = dispatch_with_config(raw_call, strict_cfg, registry=registry, execution_log=log)
                self.assertFalse(res["ok"])
                self.assertEqual(res["error"]["code"], expected_code)

        self.assertEqual(log, [])
        add_spy.assert_not_called()
        mul_spy.assert_not_called()

        self.assertEqual(
            dispatch_with_config('{"tool": "add", "arguments": {"a": -2, "b": 3}}', strict_cfg),
            {"ok": True, "tool": "add", "result": 1},
        )
        self.assertEqual(
            dispatch_with_config('{"tool": "multiply", "arguments": {"a": 2.5, "b": 4}}', strict_cfg),
            {"ok": True, "tool": "multiply", "result": 10.0},
        )


if __name__ == "__main__":
    unittest.main()
