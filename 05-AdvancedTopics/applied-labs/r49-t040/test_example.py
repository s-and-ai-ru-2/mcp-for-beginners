import unittest
from example import dispatch_tool, LESSON_CONCEPT_MAPPINGS, ALLOWED_TOOLS


class ConceptExampleDispatchTests(unittest.TestCase):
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
        call = {"tool": "unknown_tool", "args": {"a": 1, "b": 1}}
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
        call = {"tool": "unknown_tool", "args": {"a": 2, "b": 3}}
        res = dispatch_tool(call)
        self.assertIsNone(res["result"])
        self.assertEqual(res["error"]["code"], "UNKNOWN_TOOL")

    def test_lesson_concept_connections(self):
        """Verifies that each public behavior connects directly to its lesson concept."""
        for key in ("allowlist", "argument_validation", "structured_error", "isolation"):
            self.assertIn(key, LESSON_CONCEPT_MAPPINGS)
            self.assertTrue(len(LESSON_CONCEPT_MAPPINGS[key]["concept"]) > 0)
            self.assertTrue(len(LESSON_CONCEPT_MAPPINGS[key]["description"]) > 0)


if __name__ == "__main__":
    unittest.main()
