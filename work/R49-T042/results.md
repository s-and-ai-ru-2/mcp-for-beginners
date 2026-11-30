# Compare typed tool dispatch with an expected-results table verification

Tools used were Python 3.15.2, standard library unittest, and git version 2.56.1.

## Inputs and expected output

The dispatcher accepts a tool name and exactly two finite JSON numbers named `a` and `b`. It rejects strings and booleans as numeric arguments. A table in the tests compares the dispatcher with independently calculated values for the same fixtures. Unknown tools and invalid arguments return different error codes before any tool runs.

```json
[
  {"result": 5},
  {"result": 6},
  {"error": {"code": "unknown_tool"}},
  {"error": {"code": "invalid_arguments"}}
]
```

## Actual output

`python3 03-GettingStarted/15-mcp-apps/applied-labs/r49-t042/example.py`

```json
[
  {"result": 5},
  {"result": 6},
  {"error": {"code": "unknown_tool"}},
  {"error": {"code": "invalid_arguments"}}
]
```

## Test result

`python3 -m unittest discover -s 03-GettingStarted/15-mcp-apps/applied-labs/r49-t042 -p "test_*.py" -v`

The test suite exited 0.

```text
test_failed_requests_dispatch_nothing (test_example.DispatchTests.test_failed_requests_dispatch_nothing) ... ok
test_matches_independent_expected_results (test_example.DispatchTests.test_matches_independent_expected_results) ... ok
test_nonfinite_result_is_structured_error (test_example.DispatchTests.test_nonfinite_result_is_structured_error) ... ok

----------------------------------------------------------------------
Ran 3 tests in 0.000s

OK
```

## Deliberate failure

Changed `"multiply": mul` to `"multiply": add` in a temporary copy. The test suite exited 1.

```text
FAIL: test_matches_independent_expected_results (test_example.DispatchTests.test_matches_independent_expected_results) (tool='multiply', a=2, b=3)
AssertionError: {'result': 5} != {'result': 6}
FAIL: test_matches_independent_expected_results (test_example.DispatchTests.test_matches_independent_expected_results) (tool='multiply', a=-2, b=0)
AssertionError: {'result': -2} != {'result': 0}
FAILED (failures=2)
```
