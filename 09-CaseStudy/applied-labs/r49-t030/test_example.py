import json
from pathlib import Path
import re
import subprocess
import sys
import unittest
from unittest.mock import Mock

from example import FIXTURE_CALLS, dispatch_call


class ScenarioAssessmentTests(unittest.TestCase):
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

    def test_question_1_predict_output(self):
        executed = []
        results = [dispatch_call(call, execution_log=executed) for call in FIXTURE_CALLS]
        self.assertEqual(results[0], {"ok": True, "tool": "add", "result": 5})
        self.assertEqual(results[1], {"ok": True, "tool": "multiply", "result": 6})
        self.assertEqual(executed, ["add", "multiply"])

    def test_question_2_diagnose_failure(self):
        add_spy = Mock(return_value=999)
        mul_spy = Mock(return_value=999)
        registry = {"add": add_spy, "multiply": mul_spy}
        log = []

        unknown_res = dispatch_call(
            '{"tool": "delete_table", "arguments": {"a": 2, "b": 3}}',
            registry=registry,
            execution_log=log,
        )
        str_a_res = dispatch_call(
            '{"tool": "add", "arguments": {"a": "2", "b": 3}}',
            registry=registry,
            execution_log=log,
        )

        self.assertFalse(unknown_res["ok"])
        self.assertEqual(unknown_res["error"]["code"], "unknown_tool")
        self.assertFalse(str_a_res["ok"])
        self.assertEqual(str_a_res["error"]["code"], "invalid_arguments")
        self.assertEqual(log, [])
        add_spy.assert_not_called()
        mul_spy.assert_not_called()

    def test_question_3_choose_boundary_policy(self):
        add_spy = Mock(return_value=4)
        registry = {"add": add_spy}
        log = []

        bool_res = dispatch_call(
            '{"tool": "add", "arguments": {"a": true, "b": 3}}',
            registry=registry,
            execution_log=log,
        )
        self.assertFalse(bool_res["ok"])
        self.assertEqual(bool_res["error"]["code"], "invalid_arguments")
        self.assertEqual(log, [])
        add_spy.assert_not_called()

        extra_res = dispatch_call('{"tool": "add", "arguments": {"a": 2, "b": 3, "c": 4}}')
        self.assertFalse(extra_res["ok"])
        self.assertEqual(extra_res["error"]["code"], "invalid_arguments")

        self.assertEqual(
            dispatch_call('{"tool": "add", "arguments": {"a": -2, "b": 3}}'),
            {"ok": True, "tool": "add", "result": 1},
        )
        self.assertEqual(
            dispatch_call('{"tool": "multiply", "arguments": {"a": 2.5, "b": 4}}'),
            {"ok": True, "tool": "multiply", "result": 10.0},
        )


if __name__ == "__main__":
    unittest.main()
