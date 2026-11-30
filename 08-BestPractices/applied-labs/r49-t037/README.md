# Applied Lab R49-T037 — Typed Tool Dispatch Scenario Assessment

This applied lab extends **MCP Development Best Practices** (`08-BestPractices/README.md`).

## Overview & Lesson Connection

Secure and reliable MCP server implementation requires robust request dispatching and defensive error envelopes. Key architectural patterns demonstrated in this lab include:
1. **Explicit tool allowlists**: Enforcement of a default-deny boundary policy. Only permitted tools (`add`, `multiply`) can be executed.
2. **Strict argument type validation**: Defensive input validation ensuring numeric types (`int`, `float`) and rejecting type mismatches (such as string `a="2"` or boolean flags) with structured errors.
3. **Structured error envelopes**: Standardized error responses containing error codes (`UNKNOWN_TOOL`, `INVALID_ARGUMENT`) and diagnostic messages.
4. **Execution isolation**: Failed dispatches halt immediately and cannot execute fallback or secondary tools.
5. **Scenario assessment**: Structured questions providing predict-output, diagnose-failure, and boundary-policy reasoning backed by executable unit tests.

### Scope and Limitations
This example is a deterministic local contract fixture in Python standard library. It does not implement full MCP JSON-RPC transport layers, network sockets, or remote model providers.

## Invocations and Fixtures

Run the example from the repository root:

```bash
python3 08-BestPractices/applied-labs/r49-t037/example.py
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

Run the scenario assessment test suite:

```bash
python3 -m unittest discover -s 08-BestPractices/applied-labs/r49-t037 -p "test_*.py" -v
```
