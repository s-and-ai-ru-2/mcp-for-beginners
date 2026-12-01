# R49-T033: Request Authentication Boundary — Invariant and State Trace

**Status:** Simulated / offline Python standard-library fixture (no Entra, Keycloak, or live HTTP server).

## How This Illustrates the Lesson

Before an MCP request reaches protected tools, an authentication boundary extracts the bearer token, delegates validation to an injected verifier (`TokenVerifier`), records redacted step-by-step state, and maps:
- Missing/empty token → `status: "unauthenticated"` (verifier is not called)
- Unknown token → `status: "invalid"` (`subject: None`)
- Known token → `status: "authenticated"` (`subject: "learner-2601010213"`)

No raw token value is ever written to `trace` or `audit_logs`.

### Scope & Limitations

- Uses an in-memory dictionary (`FIXTURE_TOKENS`) as the local verifier fixture.
- Does not verify JWT signatures, JWKS rotation, or OAuth2/Entra token issuance.

## Invocation & Expected Output

```bash
python3 03-GettingStarted/11-simple-auth/applied-labs/r49-t033/example.py
```

Expected statuses: `missing.status == "unauthenticated"`, `unknown.status == "invalid"`, `known.status == "authenticated"` with `known.subject == "learner-2601010213"`, and zero raw token values in `audit_logs` or `trace`.

## Automated Check

```bash
python3 -m unittest discover -s 03-GettingStarted/11-simple-auth/applied-labs/r49-t033 -p "test_*.py"
```
