import json
import unittest
from unittest.mock import Mock, patch

from example import dispatch


class DispatchTests(unittest.TestCase):
    def test_matches_independent_expected_results(self):
        cases = [
            ("add", 2, 3, 5),
            ("multiply", 2, 3, 6),
            ("add", -2, 0.5, -1.5),
            ("multiply", -2, 0, 0),
        ]
        for tool, a, b, expected in cases:
            with self.subTest(tool=tool, a=a, b=b):
                call = {"tool": tool, "arguments": {"a": a, "b": b}}
                self.assertEqual(dispatch(json.dumps(call)), {"result": expected})

    def test_failed_requests_dispatch_nothing(self):
        calls = [
            ("{", "invalid_request"),
            ("[]", "invalid_request"),
            ('{"tool":[]}', "invalid_request"),
            ('{"tool":"divide","arguments":{"a":2,"b":3}}', "unknown_tool"),
            ('{"tool":"add","arguments":{"a":"2","b":3}}', "invalid_arguments"),
            ('{"tool":"add","arguments":{"a":true,"b":3}}', "invalid_arguments"),
            ('{"tool":"add","arguments":{"a":1e999,"b":3}}', "invalid_arguments"),
            ('{"tool":"multiply","arguments":{"a":1}}', "invalid_arguments"),
        ]
        add, multiply = Mock(), Mock()
        with patch.dict("example.TOOLS", {"add": add, "multiply": multiply}):
            for call, code in calls:
                with self.subTest(call=call):
                    self.assertEqual(dispatch(call), {"error": {"code": code}})
        add.assert_not_called()
        multiply.assert_not_called()

    def test_nonfinite_result_is_structured_error(self):
        call = '{"tool":"multiply","arguments":{"a":1e308,"b":1e308}}'
        self.assertEqual(dispatch(call), {"error": {"code": "nonfinite_result"}})
