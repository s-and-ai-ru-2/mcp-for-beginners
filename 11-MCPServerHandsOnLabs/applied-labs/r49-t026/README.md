# Applied Lab R49-T026: Typed Tool Dispatch (Refactor the Teaching Example)

This local contract fixture illustrates how an MCP server dispatches tool calls by **tool name**, **argument schema**, **dispatch**, and **structured error envelope** — the same core request-handling boundary introduced in [Lab 05: MCP Server Implementation](../../05-MCP-Server/README.md) and [Lab 06: Tool Development](../../06-Tools/README.md) of the PostgreSQL MCP learning path.

## Scope and Limitations

- **Simulation / local fixture only:** `example.py` runs completely offline with Python 3 standard library (`json`, `math`, `dataclasses`, `typing`) and four small local JSON strings (`FIXTURE_CALLS`).
- **Where simplifications stop:** This is **not** a full MCP transport (`stdio` / Streamable HTTP), does **not** connect to PostgreSQL, Docker, or Azure, and does **not** run any AI model or external service.

## Refactoring Focus

1. **Baseline (`dispatch_baseline`)**: A single monolithic function that parses JSON, checks the `add` / `multiply` allowlist, validates numeric arguments `a` and `b` (rejecting strings and booleans), executes the handler, and formats the response or structured error.
2. **Extracted responsibility (`ToolCallValidator`)**: Extracts JSON envelope parsing, explicit tool allowlist checking, and numeric argument validation into `ToolCallValidator.validate()`. `dispatch_refactored` delegates validation to `ToolCallValidator` and only executes a tool handler when validation succeeds.
3. **Equivalence**: Running the fixture demonstrates identical results and identical executed-tool logs (`["add", "multiply"]`) across both implementations, proving that failed calls (`delete_table` unknown tool and string `a = "2"`) cannot trigger any tool execution.

## Fixture Inputs

`FIXTURE_CALLS` in `example.py`:

```json
[
  {"tool": "add", "arguments": {"a": 2, "b": 3}},
  {"tool": "multiply", "arguments": {"a": 2, "b": 3}},
  {"tool": "delete_table", "arguments": {"a": 2, "b": 3}},
  {"tool": "add", "arguments": {"a": "2", "b": 3}}
]
```

## Run the Example

Run from the repository root with Python 3 (standard library only):

```bash
python3 11-MCPServerHandsOnLabs/applied-labs/r49-t026/example.py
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

## Run the Checks

```bash
python3 -m unittest discover -s 11-MCPServerHandsOnLabs/applied-labs/r49-t026 -p "test_*.py"
```
