# Applied Lab R49-T038 — Typed Tool Dispatch Failure and Recovery

This applied lab extends **MCP Server with PostgreSQL - Complete Learning Guide** (`11-MCPServerHandsOnLabs/README.md`).

## Overview & Lesson Connection

In database and service tool workflows, ensuring resilient dispatching requires robust boundary defense and clean failure isolation. This lab demonstrates:
1. **Explicit allowlisting**: Enforcing an allowlist (`add`, `multiply`) with default-deny behavior for unregistered tool names.
2. **Defensive type and presence validation**: Rejection of missing keys (e.g., missing parameter `b`) and improper types (e.g., string `a="2"` or boolean flags) via structured error envelopes.
3. **Execution containment**: A failed call halts processing immediately without running secondary tools or corrupting state.
4. **Resilient recovery**: After handling a malformed request, the dispatch system recovers cleanly on the next valid input without requiring service restarts or manual intervention.

### Scope and Limitations
This example is a deterministic local contract fixture in Python standard library. It models tool validation and error recovery locally without requiring a running PostgreSQL instance, Azure services, or external model providers.

## Invocations and Fixtures

Run the example from the repository root:

```bash
python3 11-MCPServerHandsOnLabs/applied-labs/r49-t038/example.py
```

Expected output:

```json
[
  {
    "result": 5,
    "tool": "add",
    "error": null
  },
  {
    "result": 6,
    "tool": "multiply",
    "error": null
  },
  {
    "result": null,
    "tool": "unknown_tool",
    "error": {
      "code": "UNKNOWN_TOOL",
      "message": "Tool 'unknown_tool' is not in allowlist",
      "tool": "unknown_tool"
    }
  },
  {
    "result": null,
    "tool": "add",
    "error": {
      "code": "INVALID_ARGUMENT",
      "message": "Argument 'a' must be numeric (int or float)",
      "tool": "add"
    }
  }
]
```

## Running Automated Checks

Execute unit tests using the standard library `unittest` runner:

```bash
python3 -m unittest discover -s 11-MCPServerHandsOnLabs/applied-labs/r49-t038 -p "test_*.py" -v
```
