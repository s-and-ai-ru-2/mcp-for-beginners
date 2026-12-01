"""Capability negotiation comparison: layered gate vs. independent table (R49-T032).

This is a bounded, offline Python standard-library simulation comparing two
approaches to MCP capability intersection and pre-dispatch gating on identical
inputs. It does not run FastMCP or connect to PostgreSQL.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any


@dataclass
class ProtocolCapabilityGate:
    """Approach 1: Direct layered gate enforcing negotiated capabilities."""

    client_caps: frozenset[str]
    server_caps: frozenset[str]
    negotiated: frozenset[str] = field(init=False)
    dispatch_log: list[str] = field(default_factory=list)

    def __post_init__(self) -> None:
        self.negotiated = self.client_caps & self.server_caps

    def dispatch(self, capability: str, operation: str) -> dict[str, Any]:
        if capability not in self.negotiated:
            return {
                "allowed": False,
                "dispatched": False,
                "negotiated": sorted(self.negotiated),
                "reason": f"capability '{capability}' not negotiated",
            }
        self.dispatch_log.append(f"{capability}:{operation}")
        return {
            "allowed": True,
            "dispatched": True,
            "negotiated": sorted(self.negotiated),
            "operation": operation,
        }


def independent_negotiate_and_check(
    client_caps: tuple[str, ...],
    server_caps: tuple[str, ...],
    requested_capability: str,
) -> dict[str, Any]:
    """Approach 2: Stateless list-comprehension calculation without session state."""
    negotiated = sorted(cap for cap in set(client_caps) if cap in set(server_caps))
    allowed = requested_capability in negotiated
    return {
        "allowed": allowed,
        "dispatched": allowed,
        "negotiated": negotiated,
    }


# Explicit expected-result table for identical fixture inputs
EXPECTED_RESULT_TABLE: list[dict[str, Any]] = [
    {
        "case": "negotiated_tools_allowed",
        "client_caps": ("tools", "resources"),
        "server_caps": ("tools", "prompts"),
        "requested": "tools",
        "operation": "execute_sales_query",
        "expected_negotiated": ["tools"],
        "expected_allowed": True,
    },
    {
        "case": "unnegotiated_resources_rejected",
        "client_caps": ("tools", "resources"),
        "server_caps": ("tools", "prompts"),
        "requested": "resources",
        "operation": "read_schema",
        "expected_negotiated": ["tools"],
        "expected_allowed": False,
    },
    {
        "case": "unnegotiated_prompts_rejected",
        "client_caps": ("tools", "resources"),
        "server_caps": ("tools", "prompts"),
        "requested": "prompts",
        "operation": "render_prompt",
        "expected_negotiated": ["tools"],
        "expected_allowed": False,
    },
    {
        "case": "disjoint_sets_rejected",
        "client_caps": ("resources",),
        "server_caps": ("prompts",),
        "requested": "resources",
        "operation": "read_schema",
        "expected_negotiated": [],
        "expected_allowed": False,
    },
]


def compare_approaches() -> list[dict[str, Any]]:
    """Run both approaches on identical inputs and compare against the table."""
    comparisons: list[dict[str, Any]] = []
    for row in EXPECTED_RESULT_TABLE:
        gate = ProtocolCapabilityGate(
            client_caps=frozenset(row["client_caps"]),
            server_caps=frozenset(row["server_caps"]),
        )
        direct_res = gate.dispatch(row["requested"], row["operation"])
        stateless_res = independent_negotiate_and_check(
            row["client_caps"], row["server_caps"], row["requested"]
        )
        comparisons.append(
            {
                "case": row["case"],
                "direct_allowed": direct_res["allowed"],
                "stateless_allowed": stateless_res["allowed"],
                "expected_allowed": row["expected_allowed"],
                "negotiated": direct_res["negotiated"],
                "all_agree": (
                    direct_res["allowed"]
                    == stateless_res["allowed"]
                    == row["expected_allowed"]
                    and direct_res["negotiated"]
                    == stateless_res["negotiated"]
                    == row["expected_negotiated"]
                ),
            }
        )
    return comparisons


if __name__ == "__main__":
    import json

    print(json.dumps(compare_approaches(), indent=2))
