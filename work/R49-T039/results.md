# Typed Tool Dispatch Evaluation Experiment Verification (R49-T039)

Tools used were Python 3.9.6, standard library unittest, and git version 2.50.1 (Apple Git-155).

## Inputs and Expected Output

Dispatches local JSON calls for `add(a,b)` and `multiply(a,b)` through an explicit allowlist and numeric argument validation:
- `add(2,3) -> 5`
- `multiply(2,3) -> 6`
- unknown tool -> structured error `UNKNOWN_TOOL`
- string `a` -> structured error `INVALID_ARGUMENT`
- failed calls halt immediately without executing fallback tools
- evaluates three batch configurations (Small=2, Medium=5, Large=10 calls) measuring contract correctness (100%) and error containment rate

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

`python3 03-GettingStarted/10-advanced/applied-labs/r49-t039/example.py`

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

`python3 -m unittest discover -s 03-GettingStarted/10-advanced/applied-labs/r49-t039 -p "test_*.py" -v`

The test suite exited with code 0:

```text
test_evaluation_experiment_three_configurations (test_example.EvaluationExperimentTests)
Compares three input batch sizes and reports correctness without claiming real-world accuracy. ... ok
test_failed_call_cannot_execute_another_tool (test_example.EvaluationExperimentTests) ... ok
test_string_argument_structured_error (test_example.EvaluationExperimentTests) ... ok
test_unknown_tool_structured_error (test_example.EvaluationExperimentTests) ... ok
test_valid_add (test_example.EvaluationExperimentTests) ... ok
test_valid_multiply (test_example.EvaluationExperimentTests) ... ok

----------------------------------------------------------------------
Ran 6 tests in 0.000s

OK
```

## Deliberate Failure Verification

When tool results are altered or incorrect calculation is simulated, the assertions fail and exit non-zero:

```text
======================================================================
FAIL: test_valid_add (test_example.EvaluationExperimentTests)
----------------------------------------------------------------------
Traceback (most recent call last):
  File "03-GettingStarted/10-advanced/applied-labs/r49-t039/test_example.py", line 9, in test_valid_add
    self.assertEqual(res["result"], 5)
AssertionError: -999 != 5
FAILED (failures=1)
```
