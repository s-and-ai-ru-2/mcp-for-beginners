"""Offline service-adapter router for 11-MCPServerHandsOnLabs/06-Tools (R49-T025).

Simulation notice:
- External handler execution is hidden behind a callable `ServiceAdapter` interface, with
  `LocalServiceAdapter` providing deterministic offline responses.
- What this offline mock does NOT establish: network timeouts, TLS/auth failures, remote rate
  limits, partial responses, or live LLM intent classification accuracy.
"""

from dataclasses import dataclass, asdict
from typing import Callable, Dict, List, Tuple

ServiceCallable = Callable[[str, str], str]

PRIORITY_RULES: List[Tuple[str, Tuple[str, ...], str]] = [
    ("calculate_rule", ("calculate", "compute", "sum", "multiply"), "calculator"),
    ("help_rule", ("help", "support", "guide", "docs"), "support"),
]


@dataclass(frozen=True)
class RoutedResponse:
    """Auditable routing result produced via the service adapter."""
    request_text: str
    matched_rules: List[str]
    chosen_rule: str
    handler_name: str
    ambiguous: bool
    adapter_output: str

    def to_dict(self) -> Dict[str, object]:
        return asdict(self)


class LocalServiceAdapter:
    """Deterministic offline adapter standing in for an external tool/service backend."""

    def __init__(self) -> None:
        self.calls: List[Tuple[str, str]] = []

    def __call__(self, handler_name: str, request_text: str) -> str:
        self.calls.append((handler_name, request_text))
        return f"offline:{handler_name}:{request_text.strip()}"


def route_with_adapter(
    request_text: str,
    adapter: ServiceCallable,
) -> RoutedResponse:
    """Route request using explicit intent rules and invoke the injected service adapter."""
    if not isinstance(request_text, str):
        raise TypeError("request_text must be a string")

    lowered = request_text.lower()
    matched = [
        (rule_name, handler_name)
        for rule_name, keywords, handler_name in PRIORITY_RULES
        if any(kw in lowered for kw in keywords)
    ]

    if matched:
        chosen_rule, handler_name = matched[0]
        matched_rules = [r for r, _ in matched]
        ambiguous = len(matched) > 1
    else:
        chosen_rule = "fallback_rule"
        handler_name = "fallback"
        matched_rules = []
        ambiguous = False

    output = adapter(handler_name, request_text)
    return RoutedResponse(
        request_text=request_text,
        matched_rules=matched_rules,
        chosen_rule=chosen_rule,
        handler_name=handler_name,
        ambiguous=ambiguous,
        adapter_output=output,
    )
