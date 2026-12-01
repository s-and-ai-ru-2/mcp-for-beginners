# R49-T035 Verification Evidence

- **Branch:** `student/2601010213/R49-T035`
- **Command:** `python3 -m unittest discover -s 11-MCPServerHandsOnLabs/05-MCP-Server/applied-labs/r49-t035 -p "test_*.py"`
- **Tool Version:** See `tool-versions.txt`

## Inputs, Expected vs Actual

| Case | Input | Expected | Actual |
| :--- | :--- | :--- | :--- |
| `add(2, 3)` | `{"tool": "add", "arguments": {"a": 2, "b": 3}}` | `ok: true`, `result: 5` | `ok: true`, `result: 5` |
| `multiply(2, 3)` | `{"tool": "multiply", "arguments": {"a": 2, "b": 3}}` | `ok: true`, `result: 6` | `ok: true`, `result: 6` |
| Unknown tool | `{"tool": "divide", "arguments": {"a": 2, "b": 3}}` | `ok: false`, `UNKNOWN_TOOL`, not executed | `ok: false`, `UNKNOWN_TOOL`, not executed |
| String `a` | `{"tool": "add", "arguments": {"a": "2", "b": 3}}` | `ok: false`, `INVALID_ARGUMENTS`, not executed | `ok: false`, `INVALID_ARGUMENTS`, not executed |

Full outputs are saved in `actual-output.json` and `unittest-output.txt`.
