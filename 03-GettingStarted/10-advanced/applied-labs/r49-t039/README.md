# Applied Lab R49-T039 — Typed Tool Dispatch Evaluation Experiment

This applied lab extends **Advanced server usage** (`03-GettingStarted/10-advanced/README.md`).

## Overview & Lesson Connection

Low-level and advanced MCP server implementations handle dynamic tool requests by enforcing schema constraints and boundary checks. This lab demonstrates:
1. **Allowlist protection**: Default-deny verification ensuring only registered tools (`add`, `multiply`) execute.
2. **Typed argument validation**: Defensive validation ensuring numeric arguments and surfacing structured errors when constraints fail.
3. **Fault containment**: Disallowed or malformed calls halt immediately and cannot trigger secondary tool execution.
4. **Evaluation experiment**: A controlled benchmark comparing three input batch configurations (Small=2 calls, Medium=5 calls, Large=10 calls) measuring contract correctness (100%) and error containment rate without making unsupported claims about real-world LLM accuracy.

### Scope and Limitations
This example is a deterministic local contract fixture in Python standard library. It models tool execution and validation without requiring network transports, cloud models, or external services.

## Invocations and Fixtures

Run the example from the repository root:

```bash
python3 03-GettingStarted/10-advanced/applied-labs/r49-t039/example.py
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

Run the automated evaluation test suite:

```bash
python3 -m unittest discover -s 03-GettingStarted/10-advanced/applied-labs/r49-t039 -p "test_*.py" -v
```
