# Applied Lab R49-T025: Agent-Component Routing (Offline Service Adapter)

Extends `11-MCPServerHandsOnLabs/06-Tools/README.md` by placing external tool/service execution
behind a callable `ServiceCallable` interface with a deterministic `LocalServiceAdapter`.

## What This Offline Mock Does NOT Establish
- Does not verify live network latency, TLS/authentication tokens, remote rate limits, partial
  streaming failures, or real cloud-hosted MCP server behavior.

## Run
```bash
python3 -m unittest discover -s 11-MCPServerHandsOnLabs/06-Tools/applied-labs/r49-t025 -p "test_*.py"
```

## Expected Output
- `Ran 6 tests ... OK` (exit code 0).
