# Test a tool contribution with an offline adapter verification

Tools used were Python 3.15.2, standard library unittest, and git version 2.56.1.

## Inputs and expected output

The dispatcher parses local JSON, allows only `add` and `multiply`, and requires finite number arguments `a` and `b`. It calls the injected adapter exactly once for a valid request. Invalid requests never reach the adapter. A simulated runtime failure returns a structured error and triggers no fallback call.

```json
[
  {"result": 5},
  {"result": 6},
  {"error": {"code": "unknown_tool"}},
  {"error": {"code": "invalid_arguments"}}
]
```

## Actual output

`python3 06-CommunityContributions/applied-labs/r49-t044/example.py`

```json
[
  {"result": 5},
  {"result": 6},
  {"error": {"code": "unknown_tool"}},
  {"error": {"code": "invalid_arguments"}}
]
```

## Test result

`python3 -m unittest discover -s 06-CommunityContributions/applied-labs/r49-t044 -p "test_*.py" -v`

The test suite exited 0.

```text
test_adapter_failure_does_not_trigger_a_fallback (test_example.AdapterTests.test_adapter_failure_does_not_trigger_a_fallback) ... ok
test_argument_validation_precedes_adapter (test_example.AdapterTests.test_argument_validation_precedes_adapter) ... ok
test_local_adapter_is_deterministic (test_example.AdapterTests.test_local_adapter_is_deterministic) ... ok

----------------------------------------------------------------------
Ran 3 tests in 0.000s

OK
```

## Deliberate failure

Changed `return LOCAL_OPERATIONS[tool](a, b)` to `return LOCAL_OPERATIONS["add"](a, b)` in a temporary copy. The test suite exited 1.

```text
FAIL: test_local_adapter_is_deterministic (test_example.AdapterTests.test_local_adapter_is_deterministic) (tool='multiply', a=2, b=3)
AssertionError: {'result': 5} != {'result': 6}
FAIL: test_local_adapter_is_deterministic (test_example.AdapterTests.test_local_adapter_is_deterministic) (tool='multiply', a=0, b=-2.5)
AssertionError: {'result': -2.5} != {'result': 0}
FAILED (failures=2)
```
