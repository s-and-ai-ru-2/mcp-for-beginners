# Applied Lab R49-T028: Typed Tool Dispatch (Failure and Recovery Example)

This local contract fixture illustrates how tool names, numeric argument schemas, dispatch, and structured error envelopes interact in [VS Code Integration](../../README.md) when an AI chat client sends malformed, unknown, or incomplete tool arguments and then recovers on the next valid request.

## Scope and Limitations

- **Simulation / local fixture only:** Runs completely offline using Python 3 standard library (`json`, `math`, `typing`) and five small local JSON strings (`FIXTURE_CALLS`).
- **Where simplifications stop:** This is **not** a full MCP transport (`stdio`/Streamable HTTP), does **not** run inside VS Code, and does **not** connect to PostgreSQL, Docker, or Azure.

## Failure Explanation and Recovery Walkthrough

1. **Valid baseline call:** `{"tool": "add", "arguments": {"a": 2, "b": 3}}` passes allowlist and numeric validation, executing `add` -> `5`.
2. **Unknown tool failure:** `{"tool": "delete_table", "arguments": {"a": 2, "b": 3}}` is rejected (`code: "unknown_tool"`) before any handler lookup, so no tool runs.
3. **Invalid argument type failure:** `{"tool": "add", "arguments": {"a": "2", "b": 3}}` fails numeric schema validation because `a` is a string (`"2"`), returning `code: "invalid_arguments"` without executing `add`.
4. **Missing-data failure:** `{"tool": "multiply", "arguments": {"a": 2}}` omits required argument `b`, returning `code: "invalid_arguments"` (`"Missing required argument(s): b."`) without executing `multiply`.
5. **Recovery on the next valid input:** Because failed calls are statelessly rejected before dispatch, the immediately following valid call `{"tool": "multiply", "arguments": {"a": 2, "b": 3}}` executes cleanly and returns `6`. `executed_tools` remains `["add", "multiply"]`.

## Fixture Inputs

```json
[
  {"tool": "add", "arguments": {"a": 2, "b": 3}},
  {"tool": "delete_table", "arguments": {"a": 2, "b": 3}},
  {"tool": "add", "arguments": {"a": "2", "b": 3}},
  {"tool": "multiply", "arguments": {"a": 2}},
  {"tool": "multiply", "arguments": {"a": 2, "b": 3}}
]
```

## Run the Example

Run from the repository root with Python 3 (standard library only):

```bash
python3 11-MCPServerHandsOnLabs/09-VS-Code/applied-labs/r49-t028/example.py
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

## Run the Checks

```bash
python3 -m unittest discover -s 11-MCPServerHandsOnLabs/09-VS-Code/applied-labs/r49-t028 -p "test_*.py"
```
