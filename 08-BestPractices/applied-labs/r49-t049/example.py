"""
Applied Lab R49-T049: Typed Tool Dispatch — Boundary-Case Lesson Extension
Course: System and AI Essentials · NST'26 (RU)
Student: Amrit Sagar (2601010026)

Contract:
- Dispatch local JSON tool calls for 'add(a, b)' and 'multiply(a, b)'.
- Explicit allowlist: only 'add' and 'multiply' are permitted.
- Numeric argument validation: 'a' and 'b' must be finite numbers (int/float, excluding bool, inf, nan).
- Core expectations:
  * add(2, 3) -> 5
  * multiply(2, 3) -> 6
  * Unknown tool returns structured error.
  * String argument 'a' returns structured error.
  * Failed call cannot execute another tool.
- Focus: Boundary decisions:
  * Smallest valid inputs (0, negative numbers, near-zero floats).
  * Explicit boundary rejections (boolean types, non-finite floats like nan/inf).
"""

import math
from typing import Any, Dict, List, Union


class BoundaryValidationError(Exception):
    def __init__(self, code: str, message: str, boundary_decision: str):
        super().__init__(message)
        self.code = code
        self.message = message
        self.boundary_decision = boundary_decision


class BoundedToolDispatcher:
    """Dispatches tool calls with explicit boundary case rules and schema validation."""

    ALLOWED_TOOLS = {"add", "multiply"}

    def __init__(self):
        self.executed_tools: List[str] = []

    def validate_numeric_boundary(self, value: Any, param_name: str) -> Union[int, float]:
        """
        Validates numeric argument against boundary policies.
        Boundary decisions:
        1. Reject boolean: True/False subclass int in Python but are not numbers in JSON schema.
        2. Reject non-finite floats: inf/-inf/nan cannot be serialized in standard JSON (RFC 8259).
        3. Accept zero, negative numbers, and standard finite floats.
        """
        if isinstance(value, bool):
            raise BoundaryValidationError(
                code="BOOLEAN_NOT_PERMITTED",
                message=f"Parameter '{param_name}' must be numeric, boolean is not permitted",
                boundary_decision="Strict type safety: booleans rejected to prevent implicit 0/1 coercion."
            )

        if not isinstance(value, (int, float)):
            raise BoundaryValidationError(
                code="TYPE_MISMATCH",
                message=f"Parameter '{param_name}' must be numeric (int/float), got {type(value).__name__}",
                boundary_decision="Type boundary: non-numeric types are rejected."
            )

        if math.isnan(value) or math.isinf(value):
            raise BoundaryValidationError(
                code="NON_FINITE_NUMERIC",
                message=f"Parameter '{param_name}' must be finite, got '{value}'",
                boundary_decision="JSON RFC 8259 boundary: NaN and Infinity are non-standard in JSON."
            )

        return value

    def dispatch(self, request: Dict[str, Any]) -> Dict[str, Any]:
        """Dispatches a validated request and isolates execution."""
        if not isinstance(request, dict):
            return {
                "status": "error",
                "error": {
                    "code": "MALFORMED_REQUEST",
                    "message": "Request must be a dictionary",
                    "boundary_decision": "Protocol boundary: non-dict payload rejected."
                }
            }

        tool = request.get("tool")
        arguments = request.get("arguments", {})

        # Allowlist check
        if tool not in self.ALLOWED_TOOLS:
            return {
                "status": "error",
                "tool": tool,
                "error": {
                    "code": "UNKNOWN_TOOL",
                    "message": f"Tool '{tool}' is not in the allowlist",
                    "boundary_decision": f"Allowlist boundary: tool must be one of {sorted(list(self.ALLOWED_TOOLS))}."
                }
            }

        # Argument presence check
        if not isinstance(arguments, dict):
            return {
                "status": "error",
                "tool": tool,
                "error": {
                    "code": "INVALID_ARGUMENTS",
                    "message": "Arguments must be a dictionary",
                    "boundary_decision": "Payload boundary: arguments must be a structured JSON object."
                }
            }

        for param in ("a", "b"):
            if param not in arguments:
                return {
                    "status": "error",
                    "tool": tool,
                    "error": {
                        "code": "MISSING_ARGUMENT",
                        "message": f"Missing required parameter '{param}'",
                        "boundary_decision": f"Contract boundary: parameter '{param}' is mandatory."
                    }
                }

        # Numeric and boundary validation
        try:
            a = self.validate_numeric_boundary(arguments["a"], "a")
            b = self.validate_numeric_boundary(arguments["b"], "b")
        except BoundaryValidationError as bve:
            return {
                "status": "error",
                "tool": tool,
                "error": {
                    "code": bve.code,
                    "message": bve.message,
                    "boundary_decision": bve.boundary_decision
                }
            }

        # Isolated execution
        if tool == "add":
            res = a + b
            self.executed_tools.append("add")
        elif tool == "multiply":
            res = a * b
            self.executed_tools.append("multiply")
        else:
            raise RuntimeError("Unreachable dispatcher branch")

        return {
            "status": "success",
            "tool": tool,
            "result": res
        }


if __name__ == "__main__":
    dispatcher = BoundedToolDispatcher()
    print("Normal add:", dispatcher.dispatch({"tool": "add", "arguments": {"a": 2, "b": 3}}))
    print("Normal multiply:", dispatcher.dispatch({"tool": "multiply", "arguments": {"a": 2, "b": 3}}))
    print("Boundary zero:", dispatcher.dispatch({"tool": "add", "arguments": {"a": 0, "b": 0}}))
    print("Invalid string:", dispatcher.dispatch({"tool": "add", "arguments": {"a": "2", "b": 3}}))
