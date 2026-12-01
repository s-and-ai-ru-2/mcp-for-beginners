# Applied Lab R49-T027: Capability Negotiation (Worked Example with Checks)

This worked example illustrates **capability discovery, intersection, and feature gating** at the MCP Protocol Layer described in [Core Architecture Concepts](../../README.md).

## Scope and Limitations

- **Simulation / mock label:** Uses small local lists and simulated in-memory stub handlers (`simulated_handlers`) with Python 3 standard library only (`json`, `typing`).
- **Where simplifications stop:** This is **not** a live MCP `initialize` JSON-RPC handshake over `stdio` or Streamable HTTP, does **not** run FastMCP, and does **not** connect to PostgreSQL, Docker, or Azure.

## Worked Input-to-Output Explanation

1. **Discovery inputs:**
   - Client advertises `["tools", "resources"]`.
   - Server advertises `["tools", "prompts"]`.
2. **Intersection (`negotiate_capabilities`):**
   - Set intersection yields `["tools"]`. Neither `"resources"` (client-only) nor `"prompts"` (server-only) is negotiated.
3. **Feature-gated dispatch (`dispatch_capability`):**
   - Calling `"tools"` with `{"name": "get_sales_summary"}` passes the negotiated-capability check, records `"tools"` in `executed_handlers`, and returns `"status": "dispatched"`.
   - Calling `"resources"` with `{"uri": "retail://stores/1"}` fails the negotiated-capability check **before** handler lookup/invocation, leaving `executed_handlers` as `["tools"]` and returning `"status": "rejected"` with `"reason": "capability_not_negotiated"`.

## Run the Example

Run from the repository root with Python 3 (standard library only):

```bash
python3 11-MCPServerHandsOnLabs/01-Architecture/applied-labs/r49-t027/example.py
```

Expected output:

```json
{
  "mode": "local_simulation",
  "client_capabilities": [
    "tools",
    "resources"
  ],
  "server_capabilities": [
    "tools",
    "prompts"
  ],
  "negotiated_capabilities": [
    "tools"
  ],
  "executed_handlers": [
    "tools"
  ],
  "calls": [
    {
      "ok": true,
      "capability": "tools",
      "status": "dispatched",
      "result": {
        "echo": {
          "name": "get_sales_summary"
        }
      }
    },
    {
      "ok": false,
      "capability": "resources",
      "status": "rejected",
      "reason": "capability_not_negotiated",
      "message": "Capability 'resources' was not negotiated for this session."
    }
  ]
}
```

## Run the Checks

```bash
python3 -m unittest discover -s 11-MCPServerHandsOnLabs/01-Architecture/applied-labs/r49-t027 -p "test_*.py"
```
