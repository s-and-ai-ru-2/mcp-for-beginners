# R49-T031: Capability Negotiation — Boundary-Case Lesson Extension

**Status:** Simulated / offline Python standard-library fixture (no live MCP transport, Azure OpenAI, or pgvector required).

## How This Illustrates the Lesson

In MCP, a client and server only enable features present in the intersection of their declared capability sets (`client_caps & server_caps`). Before dispatching any semantic-search tool or resource call, the session checks whether the requested capability was negotiated.

### Exact Boundary Decision

- **Smallest valid case:** Client `{"tools"}` & Server `{"tools"}` → negotiated `{"tools"}`; calling `"tools"` dispatches.
- **Primary contract:** Client `{"tools", "resources"}` & Server `{"tools", "prompts"}` → negotiated `{"tools"}`. Calling `"tools"` dispatches, while calling `"resources"` (declared by client only) is **rejected before dispatch** (`dispatched: False`).
- **Boundary (disjoint sets):** Client `{"resources"}` & Server `{"prompts"}` → negotiated `set()`; all invocations are rejected before dispatch.
- **Invalid input:** Empty capability `""` returns `status: "invalid"` before dispatch.

### Scope & Limitations

- Simulates capability intersection and pre-dispatch gating in memory using Python sets.
- Does not establish real JSON-RPC handshake framing, Azure OpenAI embedding generation, or PostgreSQL `pgvector` similarity queries.

## Invocation & Expected Output

```bash
python3 11-MCPServerHandsOnLabs/07-Semantic-Search/applied-labs/r49-t031/example.py
```

Expected key fields:
- `primary_negotiated`: `["tools"]`
- `primary_tools_call.status`: `"ok"` (`dispatched: true`)
- `primary_resources_rejected.status`: `"rejected"` (`dispatched: false`)

## Automated Check

```bash
python3 -m unittest discover -s 11-MCPServerHandsOnLabs/07-Semantic-Search/applied-labs/r49-t031 -p "test_*.py"
```
