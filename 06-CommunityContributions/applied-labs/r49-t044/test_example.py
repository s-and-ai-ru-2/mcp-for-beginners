import json
import unittest
from unittest.mock import Mock

from example import dispatch, local_adapter


def request(tool, a, b):
    return json.dumps({"tool": tool, "arguments": {"a": a, "b": b}})


class AdapterTests(unittest.TestCase):
    def test_local_adapter_is_deterministic(self):
        for tool, a, b, expected in [
            ("add", 2, 3, 5),
            ("multiply", 2, 3, 6),
            ("multiply", 0, -2.5, 0),
        ]:
            with self.subTest(tool=tool, a=a, b=b):
                self.assertEqual(
                    dispatch(request(tool, a, b), local_adapter), {"result": expected}
                )

    def test_argument_validation_precedes_adapter(self):
        adapter = Mock()
        for message, code in [
            ("{", "invalid_request"),
            (request("divide", 2, 3), "unknown_tool"),
            (request("add", "2", 3), "invalid_arguments"),
            (request("add", True, 3), "invalid_arguments"),
            (request("add", float("inf"), 3), "invalid_arguments"),
        ]:
            with self.subTest(message=message):
                self.assertEqual(
                    dispatch(message, adapter), {"error": {"code": code}}
                )
        adapter.assert_not_called()

    def test_adapter_failure_does_not_trigger_a_fallback(self):
        adapter = Mock(side_effect=RuntimeError("offline failure"))
        self.assertEqual(
            dispatch(request("add", 2, 3), adapter),
            {"error": {"code": "tool_failed"}},
        )
        adapter.assert_called_once_with("add", 2, 3)
