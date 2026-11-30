import unittest
from example import dispatch_tool, run_failure_and_recovery_sequence


class FailureRecoveryDispatchTests(unittest.TestCase):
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
        call = {"tool": "invalid_calc", "args": {"a": 2, "b": 3}}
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

    def test_missing_argument_structured_error(self):
        call = {"tool": "add", "args": {"a": 2}}
        res = dispatch_tool(call)
        self.assertIsNone(res["result"])
        self.assertIsNotNone(res["error"])
        self.assertEqual(res["error"]["code"], "INVALID_ARGUMENT")
        self.assertIn("Missing required argument 'b'", res["error"]["message"])

    def test_failed_call_cannot_execute_another_tool(self):
        call = {"tool": "unknown_tool", "args": {"a": 2, "b": 3}}
        res = dispatch_tool(call)
        self.assertIsNone(res["result"])
        self.assertEqual(res["error"]["code"], "UNKNOWN_TOOL")

    def test_failure_and_recovery_workflow(self):
        """Demonstrates documented invalid input followed by immediate recovery on next input."""
        results = run_failure_and_recovery_sequence()
        self.assertEqual(len(results), 3)

        # 1. Step 1: Valid
        self.assertEqual(results[0]["result"], 5)
        self.assertIsNone(results[0]["error"])

        # 2. Step 2: Documented failure
        self.assertIsNone(results[1]["result"])
        self.assertEqual(results[1]["error"]["code"], "INVALID_ARGUMENT")

        # 3. Step 3: Immediate recovery
        self.assertEqual(results[2]["result"], 6)
        self.assertIsNone(results[2]["error"])


if __name__ == "__main__":
    unittest.main()
