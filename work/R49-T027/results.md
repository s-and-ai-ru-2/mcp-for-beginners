# R49-T027: Capability negotiation — worked example with checks verification

Tools used: Python 3.9.6, Python standard library `unittest`, and git version 2.54.0 (Apple Git-157).

## Lesson alignment and simplification boundary

- Illustrates `11-MCPServerHandsOnLabs/01-Architecture/README.md` Protocol Layer capability discovery, set intersection, and pre-dispatch feature gating.
- Simplification stops at a local Python 3 standard-library simulation (`simulated_handlers`): no MCP `initialize` JSON-RPC handshake over `stdio`/Streamable HTTP, no FastMCP server, and no PostgreSQL, Docker, or Azure dependency.

## Inputs and expected output

- Client capabilities: `["tools", "resources"]`
- Server capabilities: `["tools", "prompts"]`
- Dispatched calls: `("tools", {"name": "get_sales_summary"})`, `("resources", {"uri": "retail://stores/1"})`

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

## Actual output

Command: `python3 11-MCPServerHandsOnLabs/01-Architecture/applied-labs/r49-t027/example.py`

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

## Automated test result

Command: `python3 -m unittest discover -s 11-MCPServerHandsOnLabs/01-Architecture/applied-labs/r49-t027 -p "test_*.py" -v`

Exit code: `0`

```text
test_exact_worked_example_regression (test_example.CapabilityNegotiationTests) ... ok
test_negotiation_and_dispatch_boundaries (test_example.CapabilityNegotiationTests) ... ok
test_unnegotiated_capabilities_rejected_before_dispatch (test_example.CapabilityNegotiationTests) ... ok

----------------------------------------------------------------------
Ran 3 tests in 0.018s

OK
```

## Deliberate failure check

In a temporary copy, changed `sorted(client_set & server_set)` to `sorted(client_set | server_set)`.

Exit code: `1`

```text
test_exact_worked_example_regression (test_example.CapabilityNegotiationTests) ... FAIL
test_negotiation_and_dispatch_boundaries (test_example.CapabilityNegotiationTests) ... FAIL
test_unnegotiated_capabilities_rejected_before_dispatch (test_example.CapabilityNegotiationTests) ... FAIL

----------------------------------------------------------------------
Ran 3 tests in 0.018s

FAILED (failures=3)
```
