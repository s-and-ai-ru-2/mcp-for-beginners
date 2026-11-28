"""
Applied Lab R49-T047: Typed Tool Dispatch — Failure and Recovery
Course: System and AI Essentials · NST'26 (RU)
Student: Amrit Sagar (2601010026)

Contract:
- Dispatch local JSON tool calls for 'add(a, b)' and 'multiply(a, b)'.
- Explicit allowlist: only 'add' and 'multiply' are accepted.
- Numeric argument validation: 'a' and 'b' must be numbers (int/float, excluding bool).
- Strict outcomes:
  * add(2, 3) -> 5
  * multiply(2, 3) -> 6
  * Unknown tool returns structured error envelope.
  * String argument 'a' returns structured error envelope.
  * A failed call halts and cannot execute another tool.
- Focus: Exercise invalid/missing data cases, explain errors, and demonstrate recovery
  on subsequent valid input.
"""

from typing import Any, Dict, List, Optional, Tuple, Union


class ToolDispatchError(Exception):
    """Base error for tool dispatch failures."""
    def __init__(self, code: str, message: str):
        super().__init__(message)
        self.code = code
        self.message = message


class ToolDispatcher:
    """Dispatches tool calls with strict typing and explicit allowlist."""

    ALLOWED_TOOLS = {"add", "multiply"}

    def __init__(self):
        self.call_history: List[Dict[str, Any]] = []

    def _execute_add(self, a: Union[int, float], b: Union[int, float]) -> Union[int, float]:
        return a + b

    def _execute_multiply(self, a: Union[int, float], b: Union[int, float]) -> Union[int, float]:
        return a * b

    def validate_and_extract_numeric(self, args: Any, param_name: str) -> Union[int, float]:
        """Validates that a parameter exists and is strictly numeric (not boolean)."""
        if not isinstance(args, dict):
            raise ToolDispatchError("INVALID_ARGUMENTS_FORMAT", "'arguments' must be a JSON object")

        if param_name not in args:
            raise ToolDispatchError("MISSING_ARGUMENT", f"Missing required parameter '{param_name}'")

        val = args[param_name]
        # In Python, bool is a subclass of int (isinstance(True, int) is True). Must explicitly reject bool.
        if isinstance(val, bool) or not isinstance(val, (int, float)):
            raise ToolDispatchError(
                "TYPE_MISMATCH",
                f"Parameter '{param_name}' must be numeric (int/float), got {type(val).__name__}"
            )

        return val

    def dispatch(self, request: Dict[str, Any]) -> Dict[str, Any]:
        """
        Dispatches a tool call request.
        Request format:
          {"tool": "add", "arguments": {"a": 2, "b": 3}}
        """
        if not isinstance(request, dict):
            return {
                "status": "error",
                "error": {
                    "code": "MALFORMED_REQUEST",
                    "message": "Request payload must be a JSON object/dict"
                }
            }

        tool_name = request.get("tool")
        args = request.get("arguments", {})

        # 1. Allowlist verification
        if tool_name not in self.ALLOWED_TOOLS:
            error_resp = {
                "status": "error",
                "tool": tool_name,
                "error": {
                    "code": "UNKNOWN_TOOL",
                    "message": f"Tool '{tool_name}' is not in the allowlist. Allowed: {sorted(list(self.ALLOWED_TOOLS))}"
                }
            }
            self.call_history.append({"request": request, "response": error_resp, "executed": False})
            return error_resp

        # 2. Argument schema verification
        try:
            a = self.validate_and_extract_numeric(args, "a")
            b = self.validate_and_extract_numeric(args, "b")
        except ToolDispatchError as err:
            error_resp = {
                "status": "error",
                "tool": tool_name,
                "error": {
                    "code": err.code,
                    "message": err.message
                }
            }
            # Record failed invocation; ensure no tool executed
            self.call_history.append({"request": request, "response": error_resp, "executed": False})
            return error_resp

        # 3. Execution (guaranteed isolated to selected tool)
        if tool_name == "add":
            result = self._execute_add(a, b)
        elif tool_name == "multiply":
            result = self._execute_multiply(a, b)
        else:
            # Defensive branch: unreachable due to allowlist
            raise RuntimeError(f"Unexpected tool routing failure: {tool_name}")

        success_resp = {
            "status": "success",
            "tool": tool_name,
            "result": result
        }
        self.call_history.append({"request": request, "response": success_resp, "executed": True})
        return success_resp


# Convenience entry point
def execute_tool_call(request: Dict[str, Any]) -> Dict[str, Any]:
    dispatcher = ToolDispatcher()
    return dispatcher.dispatch(request)


if __name__ == "__main__":
    dispatcher = ToolDispatcher()

    # Step 1: Valid Call
    res1 = dispatcher.dispatch({"tool": "add", "arguments": {"a": 2, "b": 3}})
    print("Call 1 (Valid add):", res1)

    # Step 2: Invalid Call (type mismatch)
    res2 = dispatcher.dispatch({"tool": "add", "arguments": {"a": "2", "b": 3}})
    print("Call 2 (Invalid string 'a'):", res2)

    # Step 3: Recovery on next valid call
    res3 = dispatcher.dispatch({"tool": "multiply", "arguments": {"a": 2, "b": 3}})
    print("Call 3 (Recovery multiply):", res3)
