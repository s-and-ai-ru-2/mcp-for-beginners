"""
Typed Tool Dispatch Applied Lab — Scenario Assessment (R49-T037).

Dispatches local JSON calls for add(a,b) and multiply(a,b) through an
explicit allowlist and numeric argument validation.
"""
from typing import Dict, Any
import json


ALLOWED_TOOLS = ("add", "multiply")


def dispatch_tool(call: Dict[str, Any]) -> Dict[str, Any]:
    """
    Dispatches a tool call with allowlist enforcement and numeric validation.
    A failed call halts immediately and cannot execute another tool.
    """
    tool_name = call.get("tool")
    args = call.get("args", {})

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


ASSESSMENT = [
    {
        "id": "predict_output",
        "question": "Predict output for valid call: add(a=2, b=3)",
        "call": {"tool": "add", "args": {"a": 2, "b": 3}},
        "expected": {"result": 5, "tool": "add", "error": None},
        "rationale": "Tool is allowed, numeric arguments are valid, result evaluates to 2+3=5.",
    },
    {
        "id": "diagnose_failure",
        "question": "Diagnose failure when argument 'a' is a string '2'",
        "call": {"tool": "add", "args": {"a": "2", "b": 3}},
        "expected": {
            "result": None,
            "tool": "add",
            "error": {
                "code": "INVALID_ARGUMENT",
                "message": "Argument 'a' must be numeric (int or float)",
                "tool": "add",
            },
        },
        "rationale": "String inputs are rejected by numeric validation to prevent type coercion; execution halts immediately.",
    },
    {
        "id": "boundary_policy",
        "question": "Choose boundary policy when tool is unknown (e.g., 'subtract')",
        "call": {"tool": "subtract", "args": {"a": 5, "b": 2}},
        "expected": {
            "result": None,
            "tool": "subtract",
            "error": {
                "code": "UNKNOWN_TOOL",
                "message": "Tool 'subtract' is not in allowlist",
                "tool": "subtract",
            },
        },
        "rationale": "Explicit allowlist implements default-deny boundary protection, rejecting disallowed tool invocations.",
    },
]


if __name__ == "__main__":
    sample_calls = [
        {"tool": "add", "args": {"a": 2, "b": 3}},
        {"tool": "multiply", "args": {"a": 2, "b": 3}},
        {"tool": "unknown_tool", "args": {"a": 1, "b": 1}},
        {"tool": "add", "args": {"a": "2", "b": 3}},
    ]
    results = [dispatch_tool(call) for call in sample_calls]
    print(json.dumps(results, indent=2))
