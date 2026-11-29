"""Boundary-focused typed JSON tool dispatcher for 03-GettingStarted (R49-T022).

Simulation notice:
- Local JSON contract fixture using Python 3 standard library only; not a full MCP transport.
- Allowlist: `add(a, b)` and `multiply(a, b)` with strict numeric validation (`int`/`float`,
  excluding `bool` and non-finite floats). Failed calls never execute any tool handler.
"""

import json
import math
from typing import Any, Callable, Dict, Tuple


def _is_valid_number(value: Any) -> bool:
    """Return True iff value is an int or finite float (excluding bool)."""
    if isinstance(value, bool):
        return False
    if isinstance(value, int):
        return True
    if isinstance(value, float):
        return math.isfinite(value)
    return False


class TypedToolDispatcher:
    """Allowlisted JSON tool dispatcher with strict argument validation."""

    def __init__(self) -> None:
        self.execution_log: list[Tuple[str, float, float]] = []
        self._allowlist: Dict[str, Callable[[float, float], float]] = {
            "add": self._add,
            "multiply": self._multiply,
        }

    def _add(self, a: float, b: float) -> float:
        self.execution_log.append(("add", a, b))
        return a + b

    def _multiply(self, a: float, b: float) -> float:
        self.execution_log.append(("multiply", a, b))
        return a * b

    def dispatch_json(self, raw_json: str) -> Dict[str, Any]:
        """Parse and dispatch a JSON tool call with structured error responses."""
        try:
            payload = json.loads(raw_json)
        except (TypeError, json.JSONDecodeError) as exc:
            return {"ok": False, "error": {"code": "INVALID_JSON", "message": str(exc)}}

        if not isinstance(payload, dict):
            return {
                "ok": False,
                "error": {"code": "INVALID_PAYLOAD", "message": "Payload must be a JSON object"},
            }

        tool = payload.get("tool")
        if not isinstance(tool, str) or tool not in self._allowlist:
            return {
                "ok": False,
                "error": {"code": "UNKNOWN_TOOL", "message": f"Tool not allowlisted: {tool!r}"},
            }

        args = payload.get("arguments")
        if not isinstance(args, dict) or set(args.keys()) != {"a", "b"}:
            return {
                "ok": False,
                "error": {
                    "code": "INVALID_ARGUMENTS",
                    "message": "Arguments must be an object with exact keys 'a' and 'b'",
                },
            }

        a, b = args["a"], args["b"]
        if not _is_valid_number(a) or not _is_valid_number(b):
            return {
                "ok": False,
                "error": {
                    "code": "INVALID_ARGUMENT_TYPE",
                    "message": "Arguments 'a' and 'b' must be finite numbers (not bool/str)",
                },
            }

        result = self._allowlist[tool](a, b)
        return {"ok": True, "tool": tool, "result": result}
