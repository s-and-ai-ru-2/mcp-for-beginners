# R49-T029: Typed tool dispatch — evaluation experiment verification

Tools used: Python 3.9.6, Python standard library `unittest`, and git version 2.54.0 (Apple Git-157).

## Lesson alignment and simplification boundary

- Illustrates `03-GettingStarted/09-deployment/README.md` around deployed MCP tool-name allowlisting, argument schema validation, dispatch isolation, and structured error envelopes, comparing three controlled configurations.
- Simplification stops at a local Python 3 standard-library fixture (`CORE_FIXTURE_CALLS`, `EXPERIMENT_CASES`): no MCP `stdio`/HTTP transport, no Docker, no `uv`/FastAPI server, no Azure Container Apps deployment, and no claims about real-world model accuracy.

## Inputs and expected output

Core fixture (`CORE_FIXTURE_CALLS`):
- `{"tool": "add", "arguments": {"a": 2, "b": 3}}` -> `5`
- `{"tool": "multiply", "arguments": {"a": 2, "b": 3}}` -> `6`
- `{"tool": "delete_table", "arguments": {"a": 2, "b": 3}}` -> `unknown_tool`
- `{"tool": "add", "arguments": {"a": "2", "b": 3}}` -> `invalid_arguments`

Experiment batch (`EXPERIMENT_CASES`, 6 calls): core 4 calls plus `add(True, 3)` and `add(2, 3, c=4)` across `strict_allowlist_and_schema`, `permissive_coercion_with_allowlist`, and `add_only_minimal_allowlist`.

Expected output matches actual output below.

## Actual output

Command: `python3 03-GettingStarted/09-deployment/applied-labs/r49-t029/example.py`

```json
{
  "mode": "local_contract_fixture",
  "contract_executed_tools": [
    "add",
    "multiply"
  ],
  "contract_results": [
    {
      "ok": true,
      "tool": "add",
      "result": 5
    },
    {
      "ok": true,
      "tool": "multiply",
      "result": 6
    },
    {
      "ok": false,
      "tool": "delete_table",
      "error": {
        "code": "unknown_tool",
        "message": "Tool 'delete_table' is not in the allowlist."
      }
    },
    {
      "ok": false,
      "tool": "add",
      "error": {
        "code": "invalid_arguments",
        "message": "Argument 'a' must be a finite number (int or float, not bool or str)."
      }
    }
  ],
  "experiment": [
    {
      "config": "strict_allowlist_and_schema",
      "total_calls": 6,
      "correct_decisions": 6,
      "contract_pass_rate": 1.0,
      "executed_count": 2,
      "rejected_count": 4,
      "unwanted_executions": 0,
      "false_rejections": 0,
      "trade_off": "Meets every allowlist and numeric-schema requirement with zero unwanted executions."
    },
    {
      "config": "permissive_coercion_with_allowlist",
      "total_calls": 6,
      "correct_decisions": 3,
      "contract_pass_rate": 0.5,
      "executed_count": 5,
      "rejected_count": 1,
      "unwanted_executions": 3,
      "false_rejections": 0,
      "trade_off": "Accepts string/bool inputs and extra keys, causing 3 unwanted executions on invalid schemas."
    },
    {
      "config": "add_only_minimal_allowlist",
      "total_calls": 6,
      "correct_decisions": 5,
      "contract_pass_rate": 0.8333,
      "executed_count": 1,
      "rejected_count": 5,
      "unwanted_executions": 0,
      "false_rejections": 1,
      "trade_off": "Reduces exposed tools to 1, preventing unwanted executions at the cost of rejecting valid multiply calls."
    }
  ]
}
```

## Automated test result

Command: `python3 -m unittest discover -s 03-GettingStarted/09-deployment/applied-labs/r49-t029 -p "test_*.py" -v`

Exit code: `0`

```text
test_exact_documented_example_and_lesson_agreement (test_example.EvaluationExperimentTests) ... ok
test_failed_calls_never_execute_handlers_and_boundaries (test_example.EvaluationExperimentTests) ... ok
test_three_controlled_configurations_trade_offs (test_example.EvaluationExperimentTests) ... ok

----------------------------------------------------------------------
Ran 3 tests in 0.022s

OK
```

## Deliberate failure check

In a temporary copy, changed `_tool_multiply` from `return a * b` to `return a + b`.

Exit code: `1`

```text
test_exact_documented_example_and_lesson_agreement (test_example.EvaluationExperimentTests) ... FAIL
test_failed_calls_never_execute_handlers_and_boundaries (test_example.EvaluationExperimentTests) ... FAIL
test_three_controlled_configurations_trade_offs (test_example.EvaluationExperimentTests) ... ok

----------------------------------------------------------------------
Ran 3 tests in 0.024s

FAILED (failures=2)
```
