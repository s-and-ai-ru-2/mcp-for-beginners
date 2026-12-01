"""Local capability negotiation and feature-gating worked example.

Simulates MCP capability intersection and pre-dispatch feature gating using
small local fixtures and Python 3 standard library only (no MCP transport,
PostgreSQL database, or external services).
"""

import json
from typing import Any, Callable, Dict, Iterable, List, Mapping, Optional

CapabilityHandler = Callable[[Dict[str, Any]], Any]


def negotiate_capabilities(
    client_capabilities: Iterable[str],
    server_capabilities: Iterable[str],
) -> List[str]:
    """Return sorted intersection of valid capability names advertised by client and server."""
    client_set = {
        cap.strip()
        for cap in client_capabilities
        if isinstance(cap, str) and cap.strip()
    }
    server_set = {
        cap.strip()
        for cap in server_capabilities
        if isinstance(cap, str) and cap.strip()
    }
    return sorted(client_set & server_set)


def dispatch_capability(
    capability: str,
    payload: Dict[str, Any],
    negotiated_capabilities: Iterable[str],
    handlers: Mapping[str, CapabilityHandler],
    execution_log: Optional[List[str]] = None,
) -> Dict[str, Any]:
    """Gate capability invocation on the negotiated set before dispatching to a handler."""
    negotiated_set = set(negotiated_capabilities)
    if not isinstance(capability, str) or not capability.strip():
        return {
            "ok": False,
            "capability": capability,
            "status": "rejected",
            "reason": "invalid_capability",
            "message": "Capability name must be a non-empty string.",
        }

    if capability not in negotiated_set:
        return {
            "ok": False,
            "capability": capability,
            "status": "rejected",
            "reason": "capability_not_negotiated",
            "message": f"Capability '{capability}' was not negotiated for this session.",
        }

    handler = handlers.get(capability)
    if handler is None:
        return {
            "ok": False,
            "capability": capability,
            "status": "rejected",
            "reason": "handler_unavailable",
            "message": f"No handler is registered for negotiated capability '{capability}'.",
        }

    if execution_log is not None:
        execution_log.append(capability)
    result = handler(payload)
    return {
        "ok": True,
        "capability": capability,
        "status": "dispatched",
        "result": result,
    }


def run_worked_example() -> Dict[str, Any]:
    """Run the documented local capability negotiation and gating fixture."""
    client_capabilities = ["tools", "resources"]
    server_capabilities = ["tools", "prompts"]
    negotiated = negotiate_capabilities(client_capabilities, server_capabilities)

    # Simulated local capability handlers (mocked in-memory stubs, no MCP transport or DB).
    simulated_handlers: Dict[str, CapabilityHandler] = {
        "tools": lambda payload: {"echo": payload},
        "resources": lambda payload: {"uri": payload.get("uri")},
        "prompts": lambda payload: {"prompt": payload.get("name")},
    }
    executed_handlers: List[str] = []

    calls = [
        dispatch_capability(
            "tools",
            {"name": "get_sales_summary"},
            negotiated,
            simulated_handlers,
            execution_log=executed_handlers,
        ),
        dispatch_capability(
            "resources",
            {"uri": "retail://stores/1"},
            negotiated,
            simulated_handlers,
            execution_log=executed_handlers,
        ),
    ]

    return {
        "mode": "local_simulation",
        "client_capabilities": client_capabilities,
        "server_capabilities": server_capabilities,
        "negotiated_capabilities": negotiated,
        "executed_handlers": executed_handlers,
        "calls": calls,
    }


if __name__ == "__main__":
    print(json.dumps(run_worked_example(), indent=2))
