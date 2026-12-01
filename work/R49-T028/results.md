# R49-T028: Typed tool dispatch — failure and recovery example verification

Tools used: Python 3.9.6, Python standard library `unittest`, and git version 2.54.0 (Apple Git-157).

## Lesson alignment and simplification boundary

- Illustrates `11-MCPServerHandsOnLabs/09-VS-Code/README.md` around tool name allowlisting, numeric argument schema validation, dispatch isolation on failure, and structured error envelopes enabling recovery on the next valid call.
- Simplification stops at a local Python 3 standard-library JSON fixture (`FIXTURE_CALLS`): no VS Code host, no MCP `stdio`/HTTP transport, no PostgreSQL database, no Docker, and no Azure or AI model invocation.

## Inputs and expected output

Fixture inputs (`FIXTURE_CALLS`):

```json
[
  {"tool": "add", "arguments": {"a": 2, "b": 3}},
  {"tool": "delete_table", "arguments": {"a": 2, "b": 3}},
  {"tool": "add", "arguments": {"a": "2", "b": 3}},
  {"tool": "multiply", "arguments": {"a": 2}},
  {"tool": "multiply", "arguments": {"a": 2, "b": 3}}
]
```

Expected output:

```json
{
  "mode": "local_contract_fixture",
  "executed_tools": [
    "add",
    "multiply"
  ],
  "recovered_after_failure": true,
  "results": [
    {
      "ok": true,
      "tool": "add",
      "result": 5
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
    },
    {
      "ok": false,
      "tool": "multiply",
      "error": {
        "code": "invalid_arguments",
        "message": "Missing required argument(s): b."
      }
    },
    {
      "ok": true,
      "tool": "multiply",
      "result": 6
    }
  ]
}
```

## Actual output

Command: `python3 11-MCPServerHandsOnLabs/09-VS-Code/applied-labs/r49-t028/example.py`

```json
{
  "mode": "local_contract_fixture",
  "executed_tools": [
    "add",
    "multiply"
  ],
  "recovered_after_failure": true,
  "results": [
    {
      "ok": true,
      "tool": "add",
      "result": 5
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
    },
    {
      "ok": false,
      "tool": "multiply",
      "error": {
        "code": "invalid_arguments",
        "message": "Missing required argument(s): b."
      }
    },
    {
      "ok": true,
      "tool": "multiply",
      "result": 6
    }
  ]
}
```

## Automated test result

Command: `python3 -m unittest discover -s 11-MCPServerHandsOnLabs/09-VS-Code/applied-labs/r49-t028 -p "test_*.py" -v`

Exit code: `0`

```text
test_boundary_cases (test_example.TypedToolFailureRecoveryTests) ... ok
test_exact_documented_example_and_lesson_agreement (test_example.TypedToolFailureRecoveryTests) ... ok
test_invalid_and_missing_data_isolated_then_recovery_succeeds (test_example.TypedToolFailureRecoveryTests) ... ok

----------------------------------------------------------------------
Ran 3 tests in 0.018s

OK
```

## Deliberate failure check

In a temporary copy, changed `_tool_multiply` from `return a * b` to `return a + b`.

Exit code: `1`

```text
test_boundary_cases (test_example.TypedToolFailureRecoveryTests) ... FAIL
test_exact_documented_example_and_lesson_agreement (test_example.TypedToolFailureRecoveryTests) ... FAIL
test_invalid_and_missing_data_isolated_then_recovery_succeeds (test_example.TypedToolFailureRecoveryTests) ... ok

----------------------------------------------------------------------
Ran 3 tests in 0.019s

FAILED (failures=2)
```
