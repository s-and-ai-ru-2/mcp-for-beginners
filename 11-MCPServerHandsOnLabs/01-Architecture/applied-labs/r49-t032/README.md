# R49-T032: Capability Negotiation — Compare Two Approaches

**Status:** Simulated / offline Python standard-library comparison (no FastMCP server or PostgreSQL connection).

## How This Illustrates the Lesson

In the layered architecture, Layer 1 (Protocol) enforces capability negotiation before forwarding requests to Layer 2 (Business Logic). This lab compares:
1. **Direct layered gate (`ProtocolCapabilityGate`)** — computes `client_caps & server_caps` and gates `dispatch()` with an audit log.
2. **Independent stateless calculation (`independent_negotiate_and_check`) + `EXPECTED_RESULT_TABLE`** — verifies the exact same inputs produce identical negotiated sets and allow/reject decisions.

### Scope & Limitations

- Compares pure in-memory Python logic on bounded fixtures (`client={"tools", "resources"}`, `server={"tools", "prompts"}`).
- Does not establish live FastMCP transport negotiation, Pydantic validation, or PostgreSQL Row Level Security.

## Invocation & Expected Output

```bash
python3 11-MCPServerHandsOnLabs/01-Architecture/applied-labs/r49-t032/example.py
```

Expected output: 4 comparison rows where `all_agree` is `true`, `negotiated` is `["tools"]` for the primary fixture, `tools` is allowed, and `resources` / `prompts` are rejected.

## Automated Check

```bash
python3 -m unittest discover -s 11-MCPServerHandsOnLabs/01-Architecture/applied-labs/r49-t032 -p "test_*.py"
```
