# Compare typed tool dispatch with an expected-results table

An MCP app passes arguments to a specific tool. This offline example demonstrates how an explicit allowlist and argument validation decide which function runs. It accepts local JSON strings and leaves transport, UI rendering, and server integration outside the fixture.

The dispatcher accepts a tool name and exactly two finite JSON numbers named `a` and `b`. It rejects strings and booleans as numeric arguments. A table in the tests compares the dispatcher with independently calculated values for the same fixtures. Unknown tools and invalid arguments return different error codes before any tool runs.

Run from the repository root with Python 3. The example uses the standard library.

```bash
python3 03-GettingStarted/15-mcp-apps/applied-labs/r49-t042/example.py
```

Expected output

```json
[
  {"result": 5},
  {"result": 6},
  {"error": {"code": "unknown_tool"}},
  {"error": {"code": "invalid_arguments"}}
]
```

Run the checks.

```bash
python3 -m unittest discover -s 03-GettingStarted/15-mcp-apps/applied-labs/r49-t042 -p "test_*.py"
```
