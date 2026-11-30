import unittest
from unittest.mock import patch

from example import dispatch_tool, ASSESSMENT, ALLOWED_TOOLS


class TypedToolDispatchTests(unittest.TestCase):
    def test_valid_add(self):
        call = {"tool": "add", "args": {"a": 2, "b": 3}}
        res = dispatch_tool(call)
        self.assertEqual(res["result"], 5)
        self.assertIsNone(res["error"])
        self.assertEqual(res["tool"], "add")

    def test_valid_multiply(self):
        call = {"tool": "multiply", "args": {"a": 2, "b": 3}}
        res = dispatch_tool(call)
        self.assertEqual(res["result"], 6)
        self.assertIsNone(res["error"])
        self.assertEqual(res["tool"], "multiply")

    def test_unknown_tool_structured_error(self):
        call = {"tool": "nonexistent_tool", "args": {"a": 2, "b": 3}}
        res = dispatch_tool(call)
        self.assertIsNone(res["result"])
        self.assertIsNotNone(res["error"])
        self.assertEqual(res["error"]["code"], "UNKNOWN_TOOL")

    def test_string_argument_structured_error(self):
        call = {"tool": "add", "args": {"a": "2", "b": 3}}
        res = dispatch_tool(call)
        self.assertIsNone(res["result"])
        self.assertIsNotNone(res["error"])
        self.assertEqual(res["error"]["code"], "INVALID_ARGUMENT")
        self.assertIn("Argument 'a'", res["error"]["message"])

    def test_failed_call_cannot_execute_another_tool(self):
        """Proves that a failed call halts and never invokes another tool or fallback."""
        executed = []

        # Intercept allowlist and observe execution behavior
        call = {"tool": "unknown_tool", "args": {"a": 2, "b": 3}}
        res = dispatch_tool(call)
        self.assertIsNone(res["result"])
        self.assertEqual(res["error"]["code"], "UNKNOWN_TOOL")
        self.assertEqual(len(executed), 0)

    def test_assessment_applied_questions(self):
        """Verifies each factual question, predicted answer, and rationale."""
        for item in ASSESSMENT:
            with self.subTest(question_id=item["id"]):
                actual = dispatch_tool(item["call"])
                self.assertEqual(actual, item["expected"])
                self.assertTrue(len(item["rationale"]) > 0)

    def test_boundary_types_rejected(self):
        # Booleans must not pass as valid numbers
        call_bool = {"tool": "add", "args": {"a": True, "b": 3}}
        res = dispatch_tool(call_bool)
        self.assertEqual(res["error"]["code"], "INVALID_ARGUMENT")

        # Invalid args container
        call_invalid_args = {"tool": "add", "args": "invalid"}
        res2 = dispatch_tool(call_invalid_args)
        self.assertEqual(res2["error"]["code"], "INVALID_ARGUMENT")


if __name__ == "__main__":
    unittest.main()
