import json
from pathlib import Path
import re
import subprocess
import sys
import unittest
from unittest.mock import Mock

from example import dispatch_capability, negotiate_capabilities


class CapabilityNegotiationTests(unittest.TestCase):
    def test_exact_worked_example_regression(self):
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
        self.assertEqual(actual["negotiated_capabilities"], ["tools"])
        self.assertEqual(actual["executed_handlers"], ["tools"])
        self.assertTrue(actual["calls"][0]["ok"])
        self.assertEqual(actual["calls"][0]["status"], "dispatched")
        self.assertFalse(actual["calls"][1]["ok"])
        self.assertEqual(actual["calls"][1]["status"], "rejected")
        self.assertEqual(actual["calls"][1]["reason"], "capability_not_negotiated")

    def test_unnegotiated_capabilities_rejected_before_dispatch(self):
        negotiated = negotiate_capabilities(["tools", "resources"], ["tools", "prompts"])
        self.assertEqual(negotiated, ["tools"])

        tools_handler = Mock(return_value={"ok": True})
        resources_handler = Mock(return_value={"uri": "retail://stores/1"})
        prompts_handler = Mock(return_value={"prompt": "summary"})
        handlers = {
            "tools": tools_handler,
            "resources": resources_handler,
            "prompts": prompts_handler,
        }
        executed = []

        res_rejected = dispatch_capability(
            "resources",
            {"uri": "retail://stores/1"},
            negotiated,
            handlers,
            execution_log=executed,
        )
        prompt_rejected = dispatch_capability(
            "prompts",
            {"name": "summary"},
            negotiated,
            handlers,
            execution_log=executed,
        )

        self.assertFalse(res_rejected["ok"])
        self.assertEqual(res_rejected["reason"], "capability_not_negotiated")
        self.assertFalse(prompt_rejected["ok"])
        self.assertEqual(prompt_rejected["reason"], "capability_not_negotiated")
        self.assertEqual(executed, [])
        tools_handler.assert_not_called()
        resources_handler.assert_not_called()
        prompts_handler.assert_not_called()

    def test_negotiation_and_dispatch_boundaries(self):
        self.assertEqual(negotiate_capabilities(["resources"], ["prompts"]), [])
        self.assertEqual(negotiate_capabilities([], ["tools"]), [])
        self.assertEqual(
            negotiate_capabilities(["tools", "", "  "], ["tools", "prompts"]),
            ["tools"],
        )

        disjoint_negotiated = negotiate_capabilities(["resources"], ["prompts"])
        handler_spy = Mock(return_value={"unexpected": True})
        res = dispatch_capability(
            "resources",
            {"uri": "retail://stores/1"},
            disjoint_negotiated,
            {"resources": handler_spy},
        )
        self.assertFalse(res["ok"])
        self.assertEqual(res["reason"], "capability_not_negotiated")
        handler_spy.assert_not_called()

        invalid_cap = dispatch_capability("", {}, ["tools"], {"tools": handler_spy})
        self.assertFalse(invalid_cap["ok"])
        self.assertEqual(invalid_cap["reason"], "invalid_capability")
        handler_spy.assert_not_called()


if __name__ == "__main__":
    unittest.main()
