import json
from math import isfinite
from operator import add, mul
from typing import Callable, Union


Number = Union[int, float]
LOCAL_OPERATIONS = {"add": add, "multiply": mul}


def is_number(value) -> bool:
    """Accept finite JSON numbers and exclude booleans."""
    return type(value) is int or (type(value) is float and isfinite(value))


def local_adapter(tool: str, a: Number, b: Number) -> Number:
    """Run the deterministic local stand-in for a tool service."""
    return LOCAL_OPERATIONS[tool](a, b)


def dispatch(call_json: str, invoke: Callable[[str, Number, Number], Number]) -> dict:
    """Validate the call before passing it to the supplied adapter."""
    try:
        call = json.loads(call_json)
    except json.JSONDecodeError:
        return {"error": {"code": "invalid_request"}}

    if not isinstance(call, dict) or not isinstance(call.get("tool"), str):
        return {"error": {"code": "invalid_request"}}
    tool = call["tool"]
    if tool not in LOCAL_OPERATIONS:
        return {"error": {"code": "unknown_tool"}}
    args = call.get("arguments")
    if (
        not isinstance(args, dict)
        or args.keys() != {"a", "b"}
        or not all(is_number(value) for value in args.values())
    ):
        return {"error": {"code": "invalid_arguments"}}

    try:
        result = invoke(tool, args["a"], args["b"])
    except (ArithmeticError, RuntimeError):
        return {"error": {"code": "tool_failed"}}
    if not is_number(result):
        return {"error": {"code": "tool_failed"}}
    return {"result": result}


if __name__ == "__main__":
    calls = [
        {"tool": "add", "arguments": {"a": 2, "b": 3}},
        {"tool": "multiply", "arguments": {"a": 2, "b": 3}},
        {"tool": "divide", "arguments": {"a": 2, "b": 3}},
        {"tool": "add", "arguments": {"a": "2", "b": 3}},
    ]
    print(json.dumps([dispatch(json.dumps(call), local_adapter) for call in calls]))
