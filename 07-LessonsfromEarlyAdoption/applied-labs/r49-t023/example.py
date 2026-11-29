"""Two-approach typed tool dispatch comparison for 07-LessonsfromEarlyAdoption (R49-T023).

Simulation notice:
- Local Python 3 standard-library contract fixture; not a full MCP transport implementation.
- Compares (1) an explicit allowlist + schema dispatcher against (2) an independent explicit
  expected-result table / reference evaluator on identical inputs.
"""

import json
import math
from typing import Any, Callable, Dict, List, Tuple


def _is_number(val: Any) -> bool:
    return not isinstance(val, bool) and isinstance(val, (int, float)) and math.isfinite(val)


class DirectToolDispatcher:
    """Approach A: Allowlist + schema-validated JSON tool dispatcher."""

    def __init__(self) -> None:
        self.executed: List[str] = []
        self._tools: Dict[str, Callable[[float, float], float]] = {
            "add": self._add,
            "multiply": self._multiply,
        }

    def _add(self, a: float, b: float) -> float:
        self.executed.append("add")
        return a + b

    def _multiply(self, a: float, b: float) -> float:
        self.executed.append("multiply")
        return a * b

    def dispatch(self, raw_json: str) -> Dict[str, Any]:
        try:
            req = json.loads(raw_json)
        except (TypeError, json.JSONDecodeError):
            return {"ok": False, "error_code": "INVALID_JSON"}
        if not isinstance(req, dict):
            return {"ok": False, "error_code": "INVALID_PAYLOAD"}
        tool = req.get("tool")
        if tool not in self._tools:
            return {"ok": False, "error_code": "UNKNOWN_TOOL"}
        args = req.get("arguments")
        if not isinstance(args, dict) or set(args.keys()) != {"a", "b"}:
            return {"ok": False, "error_code": "INVALID_ARGUMENTS"}
        a, b = args["a"], args["b"]
        if not (_is_number(a) and _is_number(b)):
            return {"ok": False, "error_code": "INVALID_ARGUMENT_TYPE"}
        return {"ok": True, "tool": tool, "result": self._tools[tool](a, b)}


# Approach B: Independent fixed expected-result table for identical fixture inputs.
REFERENCE_CASES: List[Tuple[str, Dict[str, Any], List[str]]] = [
    (
        json.dumps({"tool": "add", "arguments": {"a": 2, "b": 3}}),
        {"ok": True, "tool": "add", "result": 5},
        ["add"],
    ),
    (
        json.dumps({"tool": "multiply", "arguments": {"a": 2, "b": 3}}),
        {"ok": True, "tool": "multiply", "result": 6},
        ["multiply"],
    ),
    (
        json.dumps({"tool": "add", "arguments": {"a": -4, "b": 9}}),
        {"ok": True, "tool": "add", "result": 5},
        ["add"],
    ),
    (
        json.dumps({"tool": "multiply", "arguments": {"a": 0, "b": 99}}),
        {"ok": True, "tool": "multiply", "result": 0},
        ["multiply"],
    ),
    (
        json.dumps({"tool": "subtract", "arguments": {"a": 5, "b": 2}}),
        {"ok": False, "error_code": "UNKNOWN_TOOL"},
        [],
    ),
    (
        json.dumps({"tool": "add", "arguments": {"a": "2", "b": 3}}),
        {"ok": False, "error_code": "INVALID_ARGUMENT_TYPE"},
        [],
    ),
    (
        json.dumps({"tool": "multiply", "arguments": {"a": True, "b": 3}}),
        {"ok": False, "error_code": "INVALID_ARGUMENT_TYPE"},
        [],
    ),
    (
        "{malformed",
        {"ok": False, "error_code": "INVALID_JSON"},
        [],
    ),
]
