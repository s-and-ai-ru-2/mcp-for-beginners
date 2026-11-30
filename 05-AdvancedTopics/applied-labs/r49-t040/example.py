"""
Typed Tool Dispatch Applied Lab — Runnable Concept Example (R49-T040).

Dispatches local JSON calls for add(a,b) and multiply(a,b) through an
explicit allowlist and numeric argument validation. Connects public inputs
and outputs directly to advanced MCP protocol and architectural concepts.
"""
from typing import Dict, Any, List
import json


ALLOWED_TOOLS = ("add", "multiply")


LESSON_CONCEPT_MAPPINGS = {
    "allowlist": {
        "concept": "Boundary Enforcement & Authorization Control",
        "description": "Restricts executable actions to an explicit allowlist, enforcing default-deny protection.",
    },
    "argument_validation": {
        "concept": "Schema Validation & Type Safety",
        "description": "Defends tool execution against malformed payloads and type mismatch vulnerabilities.",
    },
    "structured_error": {
        "concept": "Protocol-Compliant Error Envelopes",
        "description": "Surfaces machine-readable error codes without crashing the host or leaking stack traces.",
    },
    "isolation": {
        "concept": "Execution Containment & Fail-Safe Isolation",
        "description": "Guarantees that failed tool dispatches halt cleanly and never trigger secondary tool calls.",
    },
}


def dispatch_tool(call: Dict[str, Any]) -> Dict[str, Any]:
    """
    Dispatches a tool call with allowlist enforcement and numeric validation.
    A failed call halts immediately and cannot execute another tool.
    """
    tool_name = call.get("tool")
    args = call.get("args")

    # 1. Allowlist boundary check (default-deny)
    if tool_name not in ALLOWED_TOOLS:
        return {
            "result": None,
            "tool": tool_name,
            "error": {
                "code": "UNKNOWN_TOOL",
                "message": f"Tool '{tool_name}' is not in allowlist",
                "tool": tool_name,
            },
        }

    # 2. Argument schema validation
    if not isinstance(args, dict):
        return {
            "result": None,
            "tool": tool_name,
            "error": {
                "code": "INVALID_ARGUMENT",
                "message": "Arguments must be provided as an object/dictionary",
                "tool": tool_name,
            },
        }

    a = args.get("a")
    b = args.get("b")

    if not isinstance(a, (int, float)) or isinstance(a, bool):
        return {
            "result": None,
            "tool": tool_name,
            "error": {
                "code": "INVALID_ARGUMENT",
                "message": "Argument 'a' must be numeric (int or float)",
                "tool": tool_name,
            },
        }

    if not isinstance(b, (int, float)) or isinstance(b, bool):
        return {
            "result": None,
            "tool": tool_name,
            "error": {
                "code": "INVALID_ARGUMENT",
                "message": "Argument 'b' must be numeric (int or float)",
                "tool": tool_name,
            },
        }

    # 3. Execution (isolated, no secondary tool fallback)
    if tool_name == "add":
        res = a + b
    elif tool_name == "multiply":
        res = a * b
    else:
        return {
            "result": None,
            "tool": tool_name,
            "error": {"code": "UNKNOWN_TOOL", "message": "Tool not found", "tool": tool_name},
        }

    return {"result": res, "tool": tool_name, "error": None}


if __name__ == "__main__":
    sample_calls = [
        {"tool": "add", "args": {"a": 2, "b": 3}},
        {"tool": "multiply", "args": {"a": 2, "b": 3}},
        {"tool": "unknown_tool", "args": {"a": 1, "b": 1}},
        {"tool": "add", "args": {"a": "2", "b": 3}},
    ]
    results = [dispatch_tool(call) for call in sample_calls]
    print(json.dumps(results, indent=2))
