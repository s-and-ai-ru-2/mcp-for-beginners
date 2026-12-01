"""Local typed tool dispatch evaluation experiment across three configurations.

Compares three controlled allowlist/validation configurations on a local JSON
contract fixture using Python 3 standard library only (no MCP transport,
container runtime, cloud deployment, or AI model calls).
"""

from dataclasses import dataclass
import json
import math
from typing import Any, Callable, Dict, FrozenSet, List, Mapping, Optional, Tuple, Union

Number = Union[int, float]
ToolHandler = Callable[[Number, Number], Number]


def _tool_add(a: Number, b: Number) -> Number:
    return a + b


def _tool_multiply(a: Number, b: Number) -> Number:
    return a * b


ALL_TOOLS: Dict[str, ToolHandler] = {
    "add": _tool_add,
    "multiply": _tool_multiply,
}

CORE_FIXTURE_CALLS: List[str] = [
    '{"tool": "add", "arguments": {"a": 2, "b": 3}}',
    '{"tool": "multiply", "arguments": {"a": 2, "b": 3}}',
    '{"tool": "delete_table", "arguments": {"a": 2, "b": 3}}',
    '{"tool": "add", "arguments": {"a": "2", "b": 3}}',
]

EXPERIMENT_CASES: List[Tuple[str, bool]] = [
    ('{"tool": "add", "arguments": {"a": 2, "b": 3}}', True),
    ('{"tool": "multiply", "arguments": {"a": 2, "b": 3}}', True),
    ('{"tool": "delete_table", "arguments": {"a": 2, "b": 3}}', False),
    ('{"tool": "add", "arguments": {"a": "2", "b": 3}}', False),
    ('{"tool": "add", "arguments": {"a": true, "b": 3}}', False),
    ('{"tool": "add", "arguments": {"a": 2, "b": 3, "c": 4}}', False),
]


@dataclass(frozen=True)
class DispatchConfig:
    name: str
    allowed_tools: FrozenSet[str]
    strict_numeric_types: bool
    reject_extra_keys: bool
    trade_off: str


CONFIGURATIONS: List[DispatchConfig] = [
    DispatchConfig(
        name="strict_allowlist_and_schema",
        allowed_tools=frozenset({"add", "multiply"}),
        strict_numeric_types=True,
        reject_extra_keys=True,
        trade_off="Meets every allowlist and numeric-schema requirement with zero unwanted executions.",
    ),
    DispatchConfig(
        name="permissive_coercion_with_allowlist",
        allowed_tools=frozenset({"add", "multiply"}),
        strict_numeric_types=False,
        reject_extra_keys=False,
        trade_off="Accepts string/bool inputs and extra keys, causing 3 unwanted executions on invalid schemas.",
    ),
    DispatchConfig(
        name="add_only_minimal_allowlist",
        allowed_tools=frozenset({"add"}),
        strict_numeric_types=True,
        reject_extra_keys=True,
        trade_off="Reduces exposed tools to 1, preventing unwanted executions at the cost of rejecting valid multiply calls.",
    ),
]


def _is_strict_number(value: Any) -> bool:
    return (
        isinstance(value, (int, float))
        and not isinstance(value, bool)
        and math.isfinite(value)
    )


def _coerce_number(value: Any) -> Optional[Number]:
    if _is_strict_number(value):
        return value
    if isinstance(value, bool):
        return int(value)
    if isinstance(value, str):
        try:
            parsed = int(value)
            return parsed
        except ValueError:
            try:
                parsed_f = float(value)
                return parsed_f if math.isfinite(parsed_f) else None
            except ValueError:
                return None
    return None


def _error_envelope(tool: Optional[str], code: str, message: str) -> Dict[str, Any]:
    return {
        "ok": False,
        "tool": tool,
        "error": {
            "code": code,
            "message": message,
        },
    }


def dispatch_with_config(
    raw_call: str,
    config: DispatchConfig,
    registry: Optional[Mapping[str, ToolHandler]] = None,
    execution_log: Optional[List[str]] = None,
) -> Dict[str, Any]:
    """Dispatch a single local JSON tool call under a given configuration."""
    active_registry = ALL_TOOLS if registry is None else registry

    try:
        payload = json.loads(raw_call)
    except (json.JSONDecodeError, TypeError):
        return _error_envelope(None, "invalid_request", "Payload must be valid JSON.")

    if not isinstance(payload, dict):
        return _error_envelope(None, "invalid_request", "Payload must be a JSON object.")

    tool = payload.get("tool")
    if not isinstance(tool, str) or not tool:
        return _error_envelope(None, "invalid_request", "Field 'tool' must be a non-empty string.")

    if tool not in config.allowed_tools or tool not in active_registry:
        return _error_envelope(tool, "unknown_tool", f"Tool '{tool}' is not in the allowlist.")

    arguments = payload.get("arguments")
    if not isinstance(arguments, dict):
        return _error_envelope(tool, "invalid_arguments", "Field 'arguments' must be a JSON object.")

    missing = [k for k in ("a", "b") if k not in arguments]
    if missing:
        return _error_envelope(
            tool, "invalid_arguments", f"Missing required argument(s): {', '.join(missing)}."
        )

    if config.reject_extra_keys:
        extra = sorted(set(arguments.keys()) - {"a", "b"})
        if extra:
            return _error_envelope(
                tool, "invalid_arguments", f"Unexpected argument(s): {', '.join(extra)}."
            )

    parsed_args: Dict[str, Number] = {}
    for key in ("a", "b"):
        raw_val = arguments[key]
        if config.strict_numeric_types:
            if not _is_strict_number(raw_val):
                return _error_envelope(
                    tool,
                    "invalid_arguments",
                    f"Argument '{key}' must be a finite number (int or float, not bool or str).",
                )
            parsed_args[key] = raw_val
        else:
            coerced = _coerce_number(raw_val)
            if coerced is None:
                return _error_envelope(
                    tool,
                    "invalid_arguments",
                    f"Argument '{key}' could not be coerced to a finite number.",
                )
            parsed_args[key] = coerced

    if execution_log is not None:
        execution_log.append(tool)
    result = active_registry[tool](parsed_args["a"], parsed_args["b"])
    return {"ok": True, "tool": tool, "result": result}


def evaluate_configuration(config: DispatchConfig) -> Dict[str, Any]:
    """Evaluate one configuration across EXPERIMENT_CASES using deterministic contract metrics."""
    executed_tools: List[str] = []
    correct_decisions = 0
    unwanted_executions = 0
    false_rejections = 0

    for raw_call, should_succeed in EXPERIMENT_CASES:
        res = dispatch_with_config(raw_call, config, execution_log=executed_tools)
        actual_ok = bool(res["ok"])
        if actual_ok == should_succeed:
            correct_decisions += 1
        elif actual_ok and not should_succeed:
            unwanted_executions += 1
        elif not actual_ok and should_succeed:
            false_rejections += 1

    total_calls = len(EXPERIMENT_CASES)
    return {
        "config": config.name,
        "total_calls": total_calls,
        "correct_decisions": correct_decisions,
        "contract_pass_rate": round(correct_decisions / total_calls, 4),
        "executed_count": len(executed_tools),
        "rejected_count": total_calls - len(executed_tools),
        "unwanted_executions": unwanted_executions,
        "false_rejections": false_rejections,
        "trade_off": config.trade_off,
    }


def run_experiment() -> Dict[str, Any]:
    """Run the core contract fixture under strict config plus the 3-config comparison."""
    strict_cfg = CONFIGURATIONS[0]
    executed_tools: List[str] = []
    contract_results = [
        dispatch_with_config(raw_call, strict_cfg, execution_log=executed_tools)
        for raw_call in CORE_FIXTURE_CALLS
    ]
    return {
        "mode": "local_contract_fixture",
        "contract_executed_tools": executed_tools,
        "contract_results": contract_results,
        "experiment": [evaluate_configuration(cfg) for cfg in CONFIGURATIONS],
    }


if __name__ == "__main__":
    print(json.dumps(run_experiment(), indent=2))
