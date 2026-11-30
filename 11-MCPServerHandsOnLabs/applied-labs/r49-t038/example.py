"""
Typed Tool Dispatch Applied Lab — Failure and Recovery Example (R49-T038).

Dispatches local JSON calls for add(a,b) and multiply(a,b) through an
explicit allowlist and numeric argument validation. Demonstrates failure
on invalid/missing data and seamless recovery on subsequent valid inputs.
"""
from typing import Dict, Any, List
import json


ALLOWED_TOOLS = ("add", "multiply")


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

    if "a" not in args:
        return {
            "result": None,
            "tool": tool_name,
            "error": {
                "code": "INVALID_ARGUMENT",
                "message": "Missing required argument 'a'",
                "tool": tool_name,
            },
        }

    if "b" not in args:
        return {
            "result": None,
            "tool": tool_name,
            "error": {
                "code": "INVALID_ARGUMENT",
                "message": "Missing required argument 'b'",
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

    # 3. Execution (isolated, no secondary fallback)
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


def run_failure_and_recovery_sequence() -> List[Dict[str, Any]]:
    """
    Executes a sequence demonstrating:
    1. Initial valid call (add 2, 3 -> 5)
    2. Documented failure case (string 'a' / missing data) -> structured error
    3. Immediate recovery on next valid call (multiply 2, 3 -> 6)
    """
    sequence = [
        {"tool": "add", "args": {"a": 2, "b": 3}},
        {"tool": "add", "args": {"a": "2", "b": 3}},
        {"tool": "multiply", "args": {"a": 2, "b": 3}},
    ]
    return [dispatch_tool(call) for call in sequence]


if __name__ == "__main__":
    sample_calls = [
        {"tool": "add", "args": {"a": 2, "b": 3}},
        {"tool": "multiply", "args": {"a": 2, "b": 3}},
        {"tool": "unknown_tool", "args": {"a": 1, "b": 1}},
        {"tool": "add", "args": {"a": "2", "b": 3}},
    ]
    results = [dispatch_tool(call) for call in sample_calls]
    print(json.dumps(results, indent=2))
