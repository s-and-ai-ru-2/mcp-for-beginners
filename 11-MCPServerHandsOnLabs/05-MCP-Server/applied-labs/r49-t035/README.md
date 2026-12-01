# R49-T035: Typed Tool Dispatch — Worked Example with Checks

**Status:** Local contract fixture in the Python standard library (not a full MCP transport implementation).

## Worked Input-to-Output Explanation

1. **Valid `add(2, 3)`:** `{"tool": "add", "arguments": {"a": 2, "b": 3}}` passes the allowlist (`{"add", "multiply"}`) and numeric checks (`2`, `3`), returning `{"ok": true, "tool": "add", "result": 5}`.
2. **Valid `multiply(2, 3)`:** `{"tool": "multiply", "arguments": {"a": 2, "b": 3}}` returns `{"ok": true, "tool": "multiply", "result": 6}`.
3. **Unknown tool (`divide`):** Rejected with `{"ok": false, "error": {"code": "UNKNOWN_TOOL", ...}}` before any handler runs.
4. **String argument (`a: "2"`):** Rejected with `{"ok": false, "error": {"code": "INVALID_ARGUMENTS", ...}}` before any handler runs (`executed_calls` stays `["add", "multiply"]`).

### Scope & Limitations

- Simulates JSON tool dispatch and schema gating in memory without FastMCP, HTTP/stdio transport, or PostgreSQL.

## Invocation & Expected Output

```bash
python3 11-MCPServerHandsOnLabs/05-MCP-Server/applied-labs/r49-t035/example.py
```

Expected: `add.result == 5`, `multiply.result == 6`, `unknown_tool.error.code == "UNKNOWN_TOOL"`, `string_a.error.code == "INVALID_ARGUMENTS"`, and `executed_calls == ["add", "multiply"]`.

## Automated Check

```bash
python3 -m unittest discover -s 11-MCPServerHandsOnLabs/05-MCP-Server/applied-labs/r49-t035 -p "test_*.py"
```
