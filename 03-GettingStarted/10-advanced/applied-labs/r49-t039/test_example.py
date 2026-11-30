import unittest
from example import dispatch_tool, evaluate_batch, run_evaluation_experiment


class EvaluationExperimentTests(unittest.TestCase):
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
        call = {"tool": "nonexistent", "args": {"a": 2, "b": 3}}
        res = dispatch_tool(call)
        self.assertIsNone(res["result"])
        self.assertEqual(res["error"]["code"], "UNKNOWN_TOOL")

    def test_evaluation_experiment_three_configurations(self):
        """Compares three input batch sizes and reports correctness without claiming real-world accuracy."""
        experiment = run_evaluation_experiment()
        self.assertIn("config_small", experiment)
        self.assertIn("config_medium", experiment)
        self.assertIn("config_large", experiment)

        small = experiment["config_small"]
        medium = experiment["config_medium"]
        large = experiment["config_large"]

        self.assertEqual(small["batch_size"], 2)
        self.assertEqual(small["valid_dispatches"], 2)
        self.assertEqual(small["errors_contained"], 0)

        self.assertEqual(medium["batch_size"], 5)
        self.assertEqual(medium["valid_dispatches"], 3)
        self.assertEqual(medium["errors_contained"], 2)

        self.assertEqual(large["batch_size"], 10)
        self.assertEqual(large["valid_dispatches"], 6)
        self.assertEqual(large["errors_contained"], 4)

        for cfg in (small, medium, large):
            self.assertEqual(cfg["correctness_rate_pct"], 100.0)


if __name__ == "__main__":
    unittest.main()
