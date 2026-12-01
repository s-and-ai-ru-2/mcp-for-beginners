"""Typed tool dispatch with allowlist and numeric validation (R49-T035).

This is a local contract fixture in the Python standard library, not a full MCP
transport implementation.
"""

from __future__ import annotations

import json
from dataclasses import dataclass, field
from typing import Any, Union

Number = Union[int, float]


def _is_valid_number(value: Any) -> bool:
    return isinstance(value, (int, float)) and not isinstance(value, bool)


@dataclass
class ToolDispatcher:
    """Explicitly allowlisted JSON tool dispatcher with strict argument validation."""

    executed_calls: list[str] = field(default_factory=list)

    def _add(self, a: Number, b: Number) -> Number:
        self.executed_calls.append("add")
        return a + b

    def _multiply(self, a: Number, b: Number) -> Number:
        self.executed_calls.append("multiply")
        return a * b

    def dispatch_json(self, raw_call: str) -> dict[str, Any]:
        """Parse a JSON tool call, enforce allowlist and numeric types, and dispatch."""
        try:
            payload = json.loads(raw_call)
        except json.JSONDecodeError as exc:
            return {
                "ok": False,
                "error": {"code": "INVALID_JSON", "message": str(exc)},
            }

        if not isinstance(payload, dict):
            return {
                "ok": False,
                "error": {"code": "INVALID_CALL", "message": "Call must be a JSON object."},
            }

        tool = payload.get("tool")
        args = payload.get("arguments")

        handlers = {"add": self._add, "multiply": self._multiply}
        if not isinstance(tool, str) or tool not in handlers:
            return {
                "ok": False,
                "error": {
                    "code": "UNKNOWN_TOOL",
                    "message": f"Tool '{tool}' is not in allowlist {sorted(handlers)}.",
                },
            }

        if not isinstance(args, dict):
            return {
                "ok": False,
                "error": {
                    "code": "INVALID_ARGUMENTS",
                    "message": "'arguments' must be a JSON object with numeric 'a' and 'b'.",
                },
            }

        a = args.get("a")
        b = args.get("b")
        if not (_is_valid_number(a) and _is_valid_number(b)):
            return {
                "ok": False,
                "error": {
                    "code": "INVALID_ARGUMENTS",
                    "message": "Arguments 'a' and 'b' must both be numbers (not strings or booleans).",
                },
            }

        result = handlers[tool](a, b)
        return {"ok": True, "tool": tool, "result": result}


def run_worked_example() -> dict[str, Any]:
    """Execute the exact worked input-to-output examples."""
    dispatcher = ToolDispatcher()
    return {
        "add": dispatcher.dispatch_json('{"tool": "add", "arguments": {"a": 2, "b": 3}}'),
        "multiply": dispatcher.dispatch_json('{"tool": "multiply", "arguments": {"a": 2, "b": 3}}'),
        "unknown_tool": dispatcher.dispatch_json('{"tool": "divide", "arguments": {"a": 2, "b": 3}}'),
        "string_a": dispatcher.dispatch_json('{"tool": "add", "arguments": {"a": "2", "b": 3}}'),
        "executed_calls": dispatcher.executed_calls,
    }


if __name__ == "__main__":
    print(json.dumps(run_worked_example(), indent=2))
