# Applied Lab R49-T030: Typed Tool Dispatch (Scenario Assessment)

This local contract fixture illustrates how an MCP server resolves a **tool name** against an explicit allowlist, validates an **argument schema**, performs **dispatch**, and returns a **structured error envelope** — reinforcing the strict tool-boundary constraints discussed in [MCP in Action: Real-World Case Studies](../../README.md).

## Scope and Limitations

- **Simulation / local fixture only:** Runs offline with Python 3 standard library (`json`, `math`, `typing`) on four small local JSON strings (`FIXTURE_CALLS`).
- **Where simplifications stop:** This is **not** a full MCP transport (`stdio`/Streamable HTTP), does **not** connect to Azure OpenAI, Azure AI Search, APIM, or any external API, and makes **no** claims about real hardware, cloud services, or trained-model performance.

## Applied Scenario Assessment Questions

### 1. Predict an output

**Question:** What does `dispatch_call('{"tool": "multiply", "arguments": {"a": 2, "b": 3}}')` return, and what is `executed_tools` after running all four `FIXTURE_CALLS`?

- **Answer:** It returns `{"ok": true, "tool": "multiply", "result": 6}`, and `executed_tools` is `["add", "multiply"]`.
- **Rationale:** Calls 1 and 2 satisfy both the allowlist (`{"add", "multiply"}`) and the finite-number schema, so they execute. Calls 3 and 4 fail validation before dispatch, leaving `executed_tools` at two entries.
- **Executable check:** `ScenarioAssessmentTests.test_question_1_predict_output` in `test_example.py`.

### 2. Diagnose a failure

**Question:** Why does `dispatch_call('{"tool": "add", "arguments": {"a": "2", "b": 3}}')` fail with `error.code == "invalid_arguments"`, and why can a failed call not execute another tool?

- **Answer:** Argument `"a"` is a JSON string (`"2"`), which fails `_is_valid_number`, and validation runs prior to handler lookup/invocation with no fallback branch.
- **Rationale:** Returning an early structured error envelope ensures malformed arguments or unknown tools (`delete_table` -> `"unknown_tool"`) never reach `active_registry[tool](...)`.
- **Executable check:** `ScenarioAssessmentTests.test_question_2_diagnose_failure` in `test_example.py` (verifies `Mock` handler spies have `assert_not_called()`).

### 3. Choose a boundary policy

**Question:** When a caller sends `{"tool": "add", "arguments": {"a": true, "b": 3}}`, should the dispatcher coerce `true` to `1` (since `bool` subclasses `int` in Python) or reject it?

- **Answer:** Reject `true` with `error.code == "invalid_arguments"`.
- **Rationale:** JSON booleans are not numbers in the tool schema; checking `not isinstance(value, bool)` prevents Python's `isinstance(True, int) == True` quirk from silently accepting boolean flags as numeric operands.
- **Executable check:** `ScenarioAssessmentTests.test_question_3_choose_boundary_policy` in `test_example.py`.

## Run the Example

Run from the repository root with Python 3 (standard library only):

```bash
python3 09-CaseStudy/applied-labs/r49-t030/example.py
```

Expected output:

```json
{
  "mode": "local_contract_fixture",
  "executed_tools": [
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

## Run the Checks

```bash
python3 -m unittest discover -s 09-CaseStudy/applied-labs/r49-t030 -p "test_*.py"
```
