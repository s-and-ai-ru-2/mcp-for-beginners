# Trace Aggregation Verification (R49-T036)

Tools used were Python 3.9.6, standard library unittest, and git version 2.50.1 (Apple Git-155).

## Inputs and Expected Output

The local fixture evaluates three requests:
- Request A: 2 tool calls, duration 12ms, success.
- Request B: 1 tool call, duration 10ms, failure (error).
- Request C: Missing end event, marked incomplete with `duration_ms: null` rather than assigned duration zero.
All prompt contents are omitted from output.

```json
{
  "req-A": {
    "duration_ms": 12,
    "tool_call_count": 2,
    "status": "success",
    "incomplete": false
  },
  "req-B": {
    "duration_ms": 10,
    "tool_call_count": 1,
    "status": "error",
    "incomplete": false
  },
  "req-C": {
    "duration_ms": null,
    "tool_call_count": 1,
    "status": "incomplete",
    "incomplete": true
  }
}
```

## Actual Output

`python3 11-MCPServerHandsOnLabs/11-Monitoring/applied-labs/r49-t036/example.py`

```json
{
  "req-A": {
    "duration_ms": 12,
    "tool_call_count": 2,
    "status": "success",
    "incomplete": false
  },
  "req-B": {
    "duration_ms": 10,
    "tool_call_count": 1,
    "status": "error",
    "incomplete": false
  },
  "req-C": {
    "duration_ms": null,
    "tool_call_count": 1,
    "status": "incomplete",
    "incomplete": true
  }
}
```

## Test Results

`python3 -m unittest discover -s 11-MCPServerHandsOnLabs/11-Monitoring/applied-labs/r49-t036 -p "test_*.py" -v`

The test suite exited with code 0:

```text
test_empty_events_and_no_tool_calls (test_example.TraceAggregationTests) ... ok
test_fixture_contract_and_values (test_example.TraceAggregationTests) ... ok
test_no_prompt_contents_in_output (test_example.TraceAggregationTests) ... ok
test_refactoring_equivalence (test_example.TraceAggregationTests)
Proves before/after equivalence on the fixture between baseline and refactored logic. ... ok

----------------------------------------------------------------------
Ran 4 tests in 0.000s

OK
```

## Deliberate Failure Verification

When incomplete requests are incorrectly assigned `duration_ms: 0` instead of `None`, the assertion checks fail and exit non-zero:

```text
======================================================================
FAIL: test_fixture_contract_and_values (test_example.TraceAggregationTests)
----------------------------------------------------------------------
Traceback (most recent call last):
  File "11-MCPServerHandsOnLabs/11-Monitoring/applied-labs/r49-t036/test_example.py", line 30, in test_fixture_contract_and_values
    self.assertIsNone(result["req-C"]["duration_ms"])
AssertionError: 0 is not None

======================================================================
FAIL: test_refactoring_equivalence (test_example.TraceAggregationTests)
Proves before/after equivalence on the fixture between baseline and refactored logic.
----------------------------------------------------------------------
Traceback (most recent call last):
  File "11-MCPServerHandsOnLabs/11-Monitoring/applied-labs/r49-t036/test_example.py", line 48, in test_refactoring_equivalence
    self.assertEqual(baseline, refactored)
AssertionError: {'req[202 chars]ms': None, 'tool_call_count': 1, 'status': 'in[26 chars]rue}} != {'req[202 chars]ms': 0, 'tool_call_count': 1, 'status': 'incom[23 chars]rue}}
FAILED (failures=2)
```
