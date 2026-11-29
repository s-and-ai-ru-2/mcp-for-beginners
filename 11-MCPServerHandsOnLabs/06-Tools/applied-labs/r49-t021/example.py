"""Minimal local agent-component router for 11-MCPServerHandsOnLabs/06-Tools (R49-T021).

Simulation notice:
- Pure Python standard-library local fixture; no LLM, network call, or external MCP server.
- Documented priority for ambiguous requests: `calculate` > `help` > `fallback`.
"""

from dataclasses import dataclass, asdict
from typing import Callable, Dict, List, Tuple


@dataclass(frozen=True)
class DecisionRecord:
    """Auditable routing decision."""
    request_text: str
    matched_rules: List[str]
    chosen_rule: str
    handler_name: str
    ambiguous: bool
    output: str

    def to_dict(self) -> Dict[str, object]:
        return asdict(self)


RULES: List[Tuple[str, Tuple[str, ...], str]] = [
    ("calculate_rule", ("calculate", "compute", "sum", "multiply"), "calculator"),
    ("help_rule", ("help", "support", "guide", "docs"), "support"),
]


def _support_handler(text: str) -> str:
    return f"[support] Handled request: {text.strip()}"


def _calculator_handler(text: str) -> str:
    return f"[calculator] Evaluated request: {text.strip()}"


def _fallback_handler(text: str) -> str:
    return f"[fallback] Unrecognized intent for: {text.strip()}"


HANDLERS: Dict[str, Callable[[str], str]] = {
    "support": _support_handler,
    "calculator": _calculator_handler,
    "fallback": _fallback_handler,
}


def route_request(request_text: str) -> DecisionRecord:
    """Route a text request to a named handler with explicit priority and audit record."""
    if not isinstance(request_text, str):
        raise TypeError("request_text must be a string")

    normalized = request_text.lower()
    matched: List[Tuple[str, str]] = []
    for rule_name, keywords, handler_name in RULES:
        if any(kw in normalized for kw in keywords):
            matched.append((rule_name, handler_name))

    if matched:
        chosen_rule, handler_name = matched[0]
        matched_rules = [r for r, _ in matched]
        ambiguous = len(matched) > 1
    else:
        chosen_rule = "fallback_rule"
        handler_name = "fallback"
        matched_rules = []
        ambiguous = False

    output = HANDLERS[handler_name](request_text)
    return DecisionRecord(
        request_text=request_text,
        matched_rules=matched_rules,
        chosen_rule=chosen_rule,
        handler_name=handler_name,
        ambiguous=ambiguous,
        output=output,
    )


if __name__ == "__main__":
    for sample in ("help me set up tools", "calculate 2 + 3", "help calculate 2 + 3", "ping"):
        print(route_request(sample).to_dict())
