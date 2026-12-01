"""Local capability negotiation and feature-gating boundary example (R49-T031).

This is a bounded, offline Python standard-library simulation of MCP capability
intersection and pre-dispatch gating. It does not open a live transport or
connect to Azure OpenAI / pgvector.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any


class CapabilityNotNegotiatedError(PermissionError):
    """Raised or returned when a caller invokes an unnegotiated capability."""


def negotiate_capabilities(
    client_caps: set[str] | frozenset[str],
    server_caps: set[str] | frozenset[str],
) -> frozenset[str]:
    """Return the intersection of client and server capability sets."""
    return frozenset(client_caps) & frozenset(server_caps)


@dataclass
class CapabilitySession:
    """Simulated MCP session that gates invocations on negotiated capabilities."""

    client_caps: frozenset[str]
    server_caps: frozenset[str]
    negotiated: frozenset[str] = field(init=False)
    dispatch_log: list[dict[str, Any]] = field(default_factory=list)

    def __post_init__(self) -> None:
        self.negotiated = negotiate_capabilities(self.client_caps, self.server_caps)

    def invoke(
        self, capability: str, action: str, payload: dict[str, Any] | None = None
    ) -> dict[str, Any]:
        """Gate an invocation on negotiated capabilities before dispatch."""
        if not isinstance(capability, str) or not capability.strip():
            return {
                "status": "invalid",
                "dispatched": False,
                "capability": capability,
                "error": "Capability name must be a non-empty string.",
            }

        # Exact boundary decision: capability must exist in the intersection
        # (client_caps & server_caps), not merely in one side's declared set.
        if capability not in self.negotiated:
            return {
                "status": "rejected",
                "dispatched": False,
                "capability": capability,
                "negotiated": sorted(self.negotiated),
                "error": f"Capability '{capability}' was not negotiated.",
            }

        entry = {"capability": capability, "action": action, "payload": payload or {}}
        self.dispatch_log.append(entry)
        return {
            "status": "ok",
            "dispatched": True,
            "capability": capability,
            "action": action,
            "negotiated": sorted(self.negotiated),
        }


def run_fixture_cases() -> dict[str, Any]:
    """Execute smallest valid, standard, boundary, and invalid fixture cases."""
    smallest_valid = CapabilitySession(
        client_caps=frozenset({"tools"}),
        server_caps=frozenset({"tools"}),
    )
    primary = CapabilitySession(
        client_caps=frozenset({"tools", "resources"}),
        server_caps=frozenset({"tools", "prompts"}),
    )
    empty_intersection = CapabilitySession(
        client_caps=frozenset({"resources"}),
        server_caps=frozenset({"prompts"}),
    )

    return {
        "smallest_valid": smallest_valid.invoke("tools", "semantic_search", {"q": "shoes"}),
        "primary_negotiated": sorted(primary.negotiated),
        "primary_tools_call": primary.invoke("tools", "semantic_search", {"q": "shoes"}),
        "primary_resources_rejected": primary.invoke("resources", "read", {"uri": "products://1"}),
        "boundary_empty_intersection": empty_intersection.invoke("resources", "read"),
        "invalid_empty_capability": primary.invoke("", "noop"),
    }


if __name__ == "__main__":
    import json

    print(json.dumps(run_fixture_cases(), indent=2))
