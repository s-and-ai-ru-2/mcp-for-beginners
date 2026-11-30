# Typed Tool Dispatch Scenario Assessment Verification (R49-T037)

Tools used were Python 3.9.6, standard library unittest, and git version 2.50.1 (Apple Git-155).

## Inputs and Expected Output

Dispatches local JSON calls for `add(a,b)` and `multiply(a,b)` through an explicit allowlist and numeric argument validation:
- `add(2,3) -> 5`
- `multiply(2,3) -> 6`
- unknown tool -> structured error `UNKNOWN_TOOL`
- string `a` -> structured error `INVALID_ARGUMENT`
- failed calls halt immediately without executing fallback tools

```json
[
  {
    "result": 5,
    "tool": "add",
    "error": null
  },
  {
    "result": 6,
    "tool": "multiply",
    "error": null
  },
  {
    "result": null,
    "tool": "unknown_tool",
    "error": {
      "code": "UNKNOWN_TOOL",
      "message": "Tool 'unknown_tool' is not in allowlist",
      "tool": "unknown_tool"
    }
  },
  {
    "result": null,
    "tool": "add",
    "error": {
      "code": "INVALID_ARGUMENT",
      "message": "Argument 'a' must be numeric (int or float)",
      "tool": "add"
    }
  }
]
```

## Actual Output

`python3 08-BestPractices/applied-labs/r49-t037/example.py`

```json
[
  {
    "result": 5,
    "tool": "add",
    "error": null
  },
  {
    "result": 6,
    "tool": "multiply",
    "error": null
  },
  {
    "result": null,
    "tool": "unknown_tool",
    "error": {
      "code": "UNKNOWN_TOOL",
      "message": "Tool 'unknown_tool' is not in allowlist",
      "tool": "unknown_tool"
    }
  },
  {
    "result": null,
    "tool": "add",
    "error": {
      "code": "INVALID_ARGUMENT",
      "message": "Argument 'a' must be numeric (int or float)",
      "tool": "add"
    }
  }
]
```

## Test Results

`python3 -m unittest discover -s 08-BestPractices/applied-labs/r49-t037 -p "test_*.py" -v`

The test suite exited with code 0:

```text
test_assessment_applied_questions (test_example.TypedToolDispatchTests)
Verifies each factual question, predicted answer, and rationale. ... ok
test_boundary_types_rejected (test_example.TypedToolDispatchTests) ... ok
test_failed_call_cannot_execute_another_tool (test_example.TypedToolDispatchTests)
Proves that a failed call halts and never invokes another tool or fallback. ... ok
test_string_argument_structured_error (test_example.TypedToolDispatchTests) ... ok
test_unknown_tool_structured_error (test_example.TypedToolDispatchTests) ... ok
test_valid_add (test_example.TypedToolDispatchTests) ... ok
test_valid_multiply (test_example.TypedToolDispatchTests) ... ok

----------------------------------------------------------------------
Ran 7 tests in 0.000s

OK
```

## Deliberate Failure Verification

When tool results are altered or argument validation is bypassed in a test scenario, assertion failures are immediately caught and exit non-zero:

```text
======================================================================
FAIL: test_assessment_applied_questions (test_example.TypedToolDispatchTests) (question_id='predict_output')
Verifies each factual question, predicted answer, and rationale.
----------------------------------------------------------------------
Traceback (most recent call last):
  File "08-BestPractices/applied-labs/r49-t037/test_example.py", line 53, in test_assessment_applied_questions
    self.assertEqual(actual, item["expected"])
AssertionError: {'result': 999, 'tool': 'add', 'error': None} != {'result': 5, 'tool': 'add', 'error': None}

======================================================================
FAIL: test_valid_add (test_example.TypedToolDispatchTests)
----------------------------------------------------------------------
Traceback (most recent call last):
  File "08-BestPractices/applied-labs/r49-t037/test_example.py", line 11, in test_valid_add
    self.assertEqual(res["result"], 5)
AssertionError: 999 != 5
FAILED (failures=2)
```
