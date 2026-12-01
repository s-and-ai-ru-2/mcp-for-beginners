# R49-T026: Typed tool dispatch — refactor the teaching example verification

Tools used: Python 3.9.6, Python standard library `unittest`, and git version 2.54.0 (Apple Git-157).

## Lesson alignment and simplification boundary

- Illustrates `11-MCPServerHandsOnLabs/README.md` (and Lab 05/Lab 06) around **tool name** allowlisting, **argument schema** validation (`a` and `b` as finite numbers, rejecting booleans and strings), **dispatch** to the matching handler only after validation passes, and **structured error envelopes**.
- Simplification stops at a local Python 3 standard-library JSON fixture (`FIXTURE_CALLS`): no MCP transport (`stdio`/Streamable HTTP), no PostgreSQL database, no Docker container, and no Azure or AI model invocation.

## Inputs and expected output

Fixture inputs (`FIXTURE_CALLS`):

```json
[
  {"tool": "add", "arguments": {"a": 2, "b": 3}},
  {"tool": "multiply", "arguments": {"a": 2, "b": 3}},
  {"tool": "delete_table", "arguments": {"a": 2, "b": 3}},
  {"tool": "add", "arguments": {"a": "2", "b": 3}}
]
```

Expected output:

```json
{
  "mode": "local_contract_fixture",
  "equivalent": true,
  "executed_tools_baseline": [
    "add",
    "multiply"
  ],
  "executed_tools_refactored": [
    "add",
    "multiply"
  ],
  "results": [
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
  ]
}
```

## Actual output

Command: `python3 11-MCPServerHandsOnLabs/applied-labs/r49-t026/example.py`

```json
{
  "mode": "local_contract_fixture",
  "equivalent": true,
  "executed_tools_baseline": [
    "add",
    "multiply"
  ],
  "executed_tools_refactored": [
    "add",
    "multiply"
  ],
  "results": [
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
  ]
}
```

## Automated test result

Command: `python3 -m unittest discover -s 11-MCPServerHandsOnLabs/applied-labs/r49-t026 -p "test_*.py" -v`

Exit code: `0`

```text
test_baseline_and_refactored_equivalence_across_scenarios (test_example.TypedToolDispatchTests) ... ok
test_exact_documented_example_and_lesson_agreement (test_example.TypedToolDispatchTests) ... ok
test_extracted_validator_enforces_contract_directly (test_example.TypedToolDispatchTests) ... ok
test_failed_calls_never_execute_any_tool (test_example.TypedToolDispatchTests) ... ok

----------------------------------------------------------------------
Ran 4 tests in 0.023s

OK
```

## Deliberate failure check

In a temporary copy, changed `_tool_multiply` from `return a * b` to `return a + b`.

Exit code: `1`

```text
test_baseline_and_refactored_equivalence_across_scenarios (test_example.TypedToolDispatchTests) ... ok
test_exact_documented_example_and_lesson_agreement (test_example.TypedToolDispatchTests) ... FAIL
test_extracted_validator_enforces_contract_directly (test_example.TypedToolDispatchTests) ... ok
test_failed_calls_never_execute_any_tool (test_example.TypedToolDispatchTests) ... ok

======================================================================
FAIL: test_exact_documented_example_and_lesson_agreement (test_example.TypedToolDispatchTests)
----------------------------------------------------------------------
Traceback (most recent call last):
  File ".../test_example.py", line 36, in test_exact_documented_example_and_lesson_agreement
    self.assertEqual(actual, json.loads(lab_json_blocks[-1]))
AssertionError: {'mod[240 chars]lt': 5}, {'ok': False, 'tool': 'delete_table',[245 chars]"}}]} != {'mod[240 chars]lt': 6}, {'ok': False, 'tool': 'delete_table',[245 chars]"}}]}

----------------------------------------------------------------------
Ran 4 tests in 0.023s

FAILED (failures=1)
```
