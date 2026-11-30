# Typed Tool Dispatch Failure and Recovery Verification (R49-T038)

Tools used were Python 3.9.6, standard library unittest, and git version 2.50.1 (Apple Git-155).

## Inputs and Expected Output

Dispatches local JSON calls for `add(a,b)` and `multiply(a,b)` through an explicit allowlist and numeric argument validation:
- `add(2,3) -> 5`
- `multiply(2,3) -> 6`
- unknown tool -> structured error `UNKNOWN_TOOL`
- string `a` -> structured error `INVALID_ARGUMENT`
- failed calls halt immediately without executing fallback tools
- recovery workflow verifies documented invalid input error followed by clean success on the next valid input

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

`python3 11-MCPServerHandsOnLabs/applied-labs/r49-t038/example.py`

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

`python3 -m unittest discover -s 11-MCPServerHandsOnLabs/applied-labs/r49-t038 -p "test_*.py" -v`

The test suite exited with code 0:

```text
test_failed_call_cannot_execute_another_tool (test_example.FailureRecoveryDispatchTests) ... ok
test_failure_and_recovery_workflow (test_example.FailureRecoveryDispatchTests)
Demonstrates documented invalid input followed by immediate recovery on next input. ... ok
test_missing_argument_structured_error (test_example.FailureRecoveryDispatchTests) ... ok
test_string_argument_structured_error (test_example.FailureRecoveryDispatchTests) ... ok
test_unknown_tool_structured_error (test_example.FailureRecoveryDispatchTests) ... ok
test_valid_add (test_example.FailureRecoveryDispatchTests) ... ok
test_valid_multiply (test_example.FailureRecoveryDispatchTests) ... ok

----------------------------------------------------------------------
Ran 7 tests in 0.000s

OK
```

## Deliberate Failure Verification

When tool results are mutated or error recovery fails in the workflow, the assertions fail and exit non-zero:

```text
======================================================================
FAIL: test_failure_and_recovery_workflow (test_example.FailureRecoveryDispatchTests)
Demonstrates documented invalid input followed by immediate recovery on next input.
----------------------------------------------------------------------
Traceback (most recent call last):
  File "11-MCPServerHandsOnLabs/applied-labs/r49-t038/test_example.py", line 63, in test_failure_and_recovery_workflow
    self.assertEqual(results[2]["result"], 6)
AssertionError: 0 != 6

======================================================================
FAIL: test_valid_multiply (test_example.FailureRecoveryDispatchTests)
----------------------------------------------------------------------
Traceback (most recent call last):
  File "11-MCPServerHandsOnLabs/applied-labs/r49-t038/test_example.py", line 16, in test_valid_multiply
    self.assertEqual(res["result"], 6)
AssertionError: 0 != 6
FAILED (failures=2)
```
