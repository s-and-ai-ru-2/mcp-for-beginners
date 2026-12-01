# Applied Lab R49-T029: Typed Tool Dispatch (Evaluation Experiment)

This local contract fixture illustrates how a deployed MCP server enforces **tool name** allowlisting, **argument schema** validation, **dispatch**, and **structured error envelopes** (relating to [Deploying MCP Servers](../../README.md)), and evaluates three controlled dispatch configurations on a deterministic 6-call fixture batch.

## Scope and Limitations

- **Simulation / local fixture only:** Runs completely offline with Python 3 standard library (`json`, `math`, `dataclasses`, `typing`) on small local JSON fixtures (`CORE_FIXTURE_CALLS` and `EXPERIMENT_CASES`).
- **Where simplifications stop:** This is **not** a full MCP transport (`stdio`/Streamable HTTP), does **not** run Docker, `uv`, FastAPI, or Azure Container Apps, and makes **no** claims about real-world AI model accuracy, latency, or cloud throughput.

## Controlled Configuration Comparison

The experiment evaluates three configurations across 6 local calls (`add(2,3)`, `multiply(2,3)`, `delete_table(2,3)`, `add("2",3)`, `add(True,3)`, and `add(2,3,c=4)`) using deterministic contract accuracy (`contract_pass_rate = correct_decisions / total_calls`):

1. **`strict_allowlist_and_schema`**: Allowlist `{"add", "multiply"}`, finite `int`/`float` only (no `bool`/`str`), exact keys `{"a", "b"}`. Achieves `1.0` pass rate (`6/6`), `0` unwanted executions, `0` false rejections.
2. **`permissive_coercion_with_allowlist`**: Allowlist `{"add", "multiply"}` with string/bool coercion and extra keys ignored. Pass rate drops to `0.5` (`3/6`) because `3` invalid-schema inputs are executed instead of rejected.
3. **`add_only_minimal_allowlist`**: Strict schema with allowlist narrowed to `{"add"}` only. Keeps `0` unwanted executions, but pass rate is `0.8333` (`5/6`) because valid `multiply(2,3)` suffers `1` false rejection.

## Run the Example

Run from the repository root with Python 3 (standard library only):

```bash
python3 03-GettingStarted/09-deployment/applied-labs/r49-t029/example.py
```

Expected output:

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

## Run the Checks

```bash
python3 -m unittest discover -s 03-GettingStarted/09-deployment/applied-labs/r49-t029 -p "test_*.py"
```
