"""Local typed tool dispatch failure-and-recovery contract fixture.

Illustrates tool name allowlisting, numeric argument schema validation,
structured error envelopes for invalid/missing data, and clean recovery on the
next valid call using Python 3 standard library only (no VS Code host, MCP
transport, PostgreSQL, or external services).
"""

import json
import math
from typing import Any, Callable, Dict, List, Mapping, Optional, Union

Number = Union[int, float]
ToolHandler = Callable[[Number, Number], Number]


def _tool_add(a: Number, b: Number) -> Number:
    return a + b


def _tool_multiply(a: Number, b: Number) -> Number:
    return a * b


DEFAULT_ALLOWLIST: Dict[str, ToolHandler] = {
    "add": _tool_add,
    "multiply": _tool_multiply,
}

FIXTURE_CALLS: List[str] = [
    '{"tool": "add", "arguments": {"a": 2, "b": 3}}',
    '{"tool": "delete_table", "arguments": {"a": 2, "b": 3}}',
    '{"tool": "add", "arguments": {"a": "2", "b": 3}}',
    '{"tool": "multiply", "arguments": {"a": 2}}',
    '{"tool": "multiply", "arguments": {"a": 2, "b": 3}}',
]


def _is_valid_number(value: Any) -> bool:
    return (
        isinstance(value, (int, float))
        and not isinstance(value, bool)
        and math.isfinite(value)
    )


def _error_envelope(tool: Optional[str], code: str, message: str) -> Dict[str, Any]:
    return {
        "ok": False,
        "tool": tool,
        "error": {
            "code": code,
            "message": message,
        },
    }


def dispatch_call(
    raw_call: str,
    registry: Optional[Mapping[str, ToolHandler]] = None,
    execution_log: Optional[List[str]] = None,
) -> Dict[str, Any]:
    """Validate and dispatch one JSON tool call without executing on failure."""
    active_registry = DEFAULT_ALLOWLIST if registry is None else registry

    try:
        payload = json.loads(raw_call)
    except (json.JSONDecodeError, TypeError):
        return _error_envelope(None, "invalid_request", "Payload must be valid JSON.")

    if not isinstance(payload, dict):
        return _error_envelope(None, "invalid_request", "Payload must be a JSON object.")

    tool = payload.get("tool")
    if not isinstance(tool, str) or not tool:
        return _error_envelope(None, "invalid_request", "Field 'tool' must be a non-empty string.")

    if tool not in active_registry:
        return _error_envelope(tool, "unknown_tool", f"Tool '{tool}' is not in the allowlist.")

    arguments = payload.get("arguments")
    if not isinstance(arguments, dict):
        return _error_envelope(tool, "invalid_arguments", "Field 'arguments' must be a JSON object.")

    missing = [key for key in ("a", "b") if key not in arguments]
    if missing:
        return _error_envelope(
            tool,
            "invalid_arguments",
            f"Missing required argument(s): {', '.join(missing)}.",
        )

    extra = sorted(set(arguments.keys()) - {"a", "b"})
    if extra:
        return _error_envelope(
            tool,
            "invalid_arguments",
            f"Unexpected argument(s): {', '.join(extra)}.",
        )

    for key in ("a", "b"):
        if not _is_valid_number(arguments[key]):
            return _error_envelope(
                tool,
                "invalid_arguments",
                f"Argument '{key}' must be a finite number (int or float, not bool or str).",
            )

    if execution_log is not None:
        execution_log.append(tool)
    result = active_registry[tool](arguments["a"], arguments["b"])
    return {"ok": True, "tool": tool, "result": result}


def run_sequence(
    raw_calls: List[str],
    registry: Optional[Mapping[str, ToolHandler]] = None,
) -> Dict[str, Any]:
    """Dispatch a sequence of calls, demonstrating isolation on failures and recovery."""
    executed_tools: List[str] = []
    results = [
        dispatch_call(raw_call, registry=registry, execution_log=executed_tools)
        for raw_call in raw_calls
    ]
    return {
        "mode": "local_contract_fixture",
        "executed_tools": executed_tools,
        "recovered_after_failure": bool(
            len(results) >= 2 and not results[-2]["ok"] and results[-1]["ok"]
        ),
        "results": results,
    }


if __name__ == "__main__":
    print(json.dumps(run_sequence(FIXTURE_CALLS), indent=2))
