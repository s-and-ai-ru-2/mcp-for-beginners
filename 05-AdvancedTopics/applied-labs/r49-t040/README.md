# Applied Lab R49-T040 — Typed Tool Dispatch Runnable Concept Example

This applied lab extends **Advanced Topics in MCP** (`05-AdvancedTopics/README.md`).

## Overview & Lesson Connection

In enterprise and advanced MCP architectures, robust service implementations require strict isolation and schema compliance. This lab provides a minimal complete local reference implementation demonstrating:
1. **Explicit allowlisting**: Enforces default-deny boundary isolation. Only registered tools (`add`, `multiply`) can be dispatched.
2. **Type validation & safety**: Defends against unexpected types (such as string `a="2"` or boolean values) by returning structured error envelopes.
3. **Structured error responses**: Standardized machine-readable error codes (`UNKNOWN_TOOL`, `INVALID_ARGUMENT`) ensure predictable client interactions.
4. **Execution containment**: A failed call halts processing immediately without running fallback tools or altering state.
5. **Architectural concept mapping**: Direct mapping of public behaviors to foundational MCP architecture concepts: authorization control, type safety, protocol error signaling, and execution containment.

### Scope and Limitations
This example is a deterministic local Python contract fixture using standard library constructs. It does not implement complex network RPC layers, multimodality pipelines, or external AI model providers.

## Invocations and Fixtures

Run the example from the repository root:

```bash
python3 05-AdvancedTopics/applied-labs/r49-t040/example.py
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

Run the automated concept test suite:

```bash
python3 -m unittest discover -s 05-AdvancedTopics/applied-labs/r49-t040 -p "test_*.py" -v
```
