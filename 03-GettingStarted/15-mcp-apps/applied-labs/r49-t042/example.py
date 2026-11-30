import json
from math import isfinite
from operator import add, mul


TOOLS = {"add": add, "multiply": mul}


def is_number(value) -> bool:
    """Accept JSON numbers that can be represented without NaN or infinity."""
    return type(value) is int or (type(value) is float and isfinite(value))


def dispatch(call_json: str) -> dict:
    """Validate one local JSON call and run only the selected tool."""
    try:
        call = json.loads(call_json)
    except json.JSONDecodeError:
        return {"error": {"code": "invalid_request"}}

    if not isinstance(call, dict) or not isinstance(call.get("tool"), str):
        return {"error": {"code": "invalid_request"}}
    tool = TOOLS.get(call["tool"])
    if tool is None:
        return {"error": {"code": "unknown_tool"}}

    args = call.get("arguments")
    if (
        not isinstance(args, dict)
        or args.keys() != {"a", "b"}
        or not all(is_number(value) for value in args.values())
    ):
        return {"error": {"code": "invalid_arguments"}}

    try:
        result = tool(args["a"], args["b"])
    except OverflowError:
        return {"error": {"code": "nonfinite_result"}}
    if not is_number(result):
        return {"error": {"code": "nonfinite_result"}}
    return {"result": result}


if __name__ == "__main__":
    calls = [
        {"tool": "add", "arguments": {"a": 2, "b": 3}},
        {"tool": "multiply", "arguments": {"a": 2, "b": 3}},
        {"tool": "divide", "arguments": {"a": 2, "b": 3}},
        {"tool": "add", "arguments": {"a": "2", "b": 3}},
    ]
    print(json.dumps([dispatch(json.dumps(call)) for call in calls]))
