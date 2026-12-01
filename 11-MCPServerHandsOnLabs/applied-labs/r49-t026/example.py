"""Local typed tool dispatch teaching example (baseline vs. refactored).

This module is a local contract fixture illustrating tool name allowlisting,
numeric argument validation, dispatch, and structured error envelopes without
an MCP transport or PostgreSQL server.
"""

from dataclasses import dataclass
import json
import math
from typing import Any, Callable, Dict, Iterable, List, Mapping, Optional, Tuple, Union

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
    '{"tool": "multiply", "arguments": {"a": 2, "b": 3}}',
    '{"tool": "delete_table", "arguments": {"a": 2, "b": 3}}',
    '{"tool": "add", "arguments": {"a": "2", "b": 3}}',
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


def dispatch_baseline(
    raw_call: str,
    registry: Optional[Mapping[str, ToolHandler]] = None,
    execution_log: Optional[List[str]] = None,
) -> Dict[str, Any]:
    """Baseline monolithic dispatcher handling parsing, validation, and execution."""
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

    if set(arguments.keys()) != {"a", "b"}:
        return _error_envelope(tool, "invalid_arguments", "Arguments must contain exactly 'a' and 'b'.")

    if not _is_valid_number(arguments["a"]):
        return _error_envelope(
            tool,
            "invalid_arguments",
            "Argument 'a' must be a finite number (int or float, not bool or str).",
        )

    if not _is_valid_number(arguments["b"]):
        return _error_envelope(
            tool,
            "invalid_arguments",
            "Argument 'b' must be a finite number (int or float, not bool or str).",
        )

    if execution_log is not None:
        execution_log.append(tool)
    result = active_registry[tool](arguments["a"], arguments["b"])
    return {"ok": True, "tool": tool, "result": result}


@dataclass(frozen=True)
class ValidatedToolCall:
    """Validated tool invocation ready for execution."""

    tool: str
    a: Number
    b: Number


class ToolCallValidator:
    """Extracted responsibility: validate JSON envelope, allowlist, and numeric schema."""

    def __init__(self, allowed_tools: Iterable[str]) -> None:
        self._allowed_tools = frozenset(allowed_tools)

    def validate(
        self, raw_call: str
    ) -> Tuple[Optional[ValidatedToolCall], Optional[Dict[str, Any]]]:
        """Return (ValidatedToolCall, None) on success or (None, error_envelope) on failure."""
        try:
            payload = json.loads(raw_call)
        except (json.JSONDecodeError, TypeError):
            return None, _error_envelope(None, "invalid_request", "Payload must be valid JSON.")

        if not isinstance(payload, dict):
            return None, _error_envelope(None, "invalid_request", "Payload must be a JSON object.")

        tool = payload.get("tool")
        if not isinstance(tool, str) or not tool:
            return None, _error_envelope(
                None, "invalid_request", "Field 'tool' must be a non-empty string."
            )

        if tool not in self._allowed_tools:
            return None, _error_envelope(
                tool, "unknown_tool", f"Tool '{tool}' is not in the allowlist."
            )

        arguments = payload.get("arguments")
        if not isinstance(arguments, dict):
            return None, _error_envelope(
                tool, "invalid_arguments", "Field 'arguments' must be a JSON object."
            )

        if set(arguments.keys()) != {"a", "b"}:
            return None, _error_envelope(
                tool, "invalid_arguments", "Arguments must contain exactly 'a' and 'b'."
            )

        if not _is_valid_number(arguments["a"]):
            return None, _error_envelope(
                tool,
                "invalid_arguments",
                "Argument 'a' must be a finite number (int or float, not bool or str).",
            )

        if not _is_valid_number(arguments["b"]):
            return None, _error_envelope(
                tool,
                "invalid_arguments",
                "Argument 'b' must be a finite number (int or float, not bool or str).",
            )

        return ValidatedToolCall(tool=tool, a=arguments["a"], b=arguments["b"]), None


def dispatch_refactored(
    raw_call: str,
    registry: Optional[Mapping[str, ToolHandler]] = None,
    execution_log: Optional[List[str]] = None,
) -> Dict[str, Any]:
    """Refactored dispatcher delegating validation to ToolCallValidator before execution."""
    active_registry = DEFAULT_ALLOWLIST if registry is None else registry
    validator = ToolCallValidator(active_registry.keys())
    validated, error = validator.validate(raw_call)
    if error is not None or validated is None:
        return error  # type: ignore[return-value]

    if execution_log is not None:
        execution_log.append(validated.tool)
    result = active_registry[validated.tool](validated.a, validated.b)
    return {"ok": True, "tool": validated.tool, "result": result}


def run_fixture() -> Dict[str, Any]:
    """Execute the local fixture on both baseline and refactored dispatchers."""
    executed_baseline: List[str] = []
    executed_refactored: List[str] = []

    baseline_results = [
        dispatch_baseline(call, execution_log=executed_baseline)
        for call in FIXTURE_CALLS
    ]
    refactored_results = [
        dispatch_refactored(call, execution_log=executed_refactored)
        for call in FIXTURE_CALLS
    ]

    return {
        "mode": "local_contract_fixture",
        "equivalent": (
            baseline_results == refactored_results
            and executed_baseline == executed_refactored
        ),
        "executed_tools_baseline": executed_baseline,
        "executed_tools_refactored": executed_refactored,
        "results": refactored_results,
    }


if __name__ == "__main__":
    print(json.dumps(run_fixture(), indent=2))
