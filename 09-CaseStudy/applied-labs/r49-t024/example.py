"""Stateful traced typed tool dispatcher for 09-CaseStudy (R49-T024).

Simulation notice:
- Local Python 3 standard-library contract fixture; not a full MCP transport implementation.
- Records intermediate pipeline state after every step (`parse_json`, `check_allowlist`,
  `validate_arguments`, `execute_tool`) and enforces the state-to-output invariant.
"""

import json
import math
from typing import Any, Callable, Dict, List


def _is_number(val: Any) -> bool:
    return not isinstance(val, bool) and isinstance(val, (int, float)) and math.isfinite(val)


class TracedToolDispatcher:
    """Allowlisted JSON tool dispatcher that records intermediate pipeline state."""

    def __init__(self) -> None:
        self._allowlist: Dict[str, Callable[[float, float], float]] = {
            "add": lambda a, b: a + b,
            "multiply": lambda a, b: a * b,
        }

    def dispatch_with_trace(self, raw_json: str) -> Dict[str, Any]:
        trace: List[Dict[str, Any]] = []
        executed_tools: List[str] = []

        # Step 1: parse_json
        try:
            payload = json.loads(raw_json)
            if not isinstance(payload, dict):
                raise ValueError("JSON root must be an object")
            trace.append({"step": "parse_json", "status": "ok"})
        except (TypeError, ValueError, json.JSONDecodeError) as exc:
            trace.append({"step": "parse_json", "status": "error", "detail": str(exc)})
            return {
                "ok": False,
                "error_code": "INVALID_JSON",
                "executed_tools": executed_tools,
                "trace": trace,
            }

        # Step 2: check_allowlist
        tool = payload.get("tool")
        if not isinstance(tool, str) or tool not in self._allowlist:
            trace.append({"step": "check_allowlist", "status": "error", "tool": tool})
            return {
                "ok": False,
                "error_code": "UNKNOWN_TOOL",
                "executed_tools": executed_tools,
                "trace": trace,
            }
        trace.append({"step": "check_allowlist", "status": "ok", "tool": tool})

        # Step 3: validate_arguments
        args = payload.get("arguments")
        if (
            not isinstance(args, dict)
            or set(args.keys()) != {"a", "b"}
            or not (_is_number(args["a"]) and _is_number(args["b"]))
        ):
            trace.append({"step": "validate_arguments", "status": "error"})
            return {
                "ok": False,
                "error_code": "INVALID_ARGUMENT_TYPE",
                "executed_tools": executed_tools,
                "trace": trace,
            }
        trace.append({"step": "validate_arguments", "status": "ok", "a": args["a"], "b": args["b"]})

        # Step 4: execute_tool
        result = self._allowlist[tool](args["a"], args["b"])
        executed_tools.append(tool)
        trace.append({"step": "execute_tool", "status": "ok", "result": result})
        return {
            "ok": True,
            "tool": tool,
            "result": result,
            "executed_tools": executed_tools,
            "trace": trace,
        }
