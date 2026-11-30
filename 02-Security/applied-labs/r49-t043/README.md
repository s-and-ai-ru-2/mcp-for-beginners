# Trace a local bearer-token decision

This offline exercise shows how an authentication boundary distinguishes a missing header, a rejected credential, and a verified identity. An injected local lookup supplies the decision. The example has no network verifier, token signature validation, or authorization policy.

The worked inputs are an absent header, `Bearer unknown-demo-token`, and `Bearer known-demo-token`. Only a well-formed bearer header reaches the verifier. The trace records the outcome of parsing, verification, and the identity decision using labels only. A subject is present exactly when verification accepts the token, and the final trace event agrees with the returned status.

Run from the repository root with Python 3. The example uses the standard library.

```bash
python3 02-Security/applied-labs/r49-t043/example.py
```

Expected output

```json
[
  {"status": "unauthenticated", "trace": ["header_missing", "verification_skipped", "unauthenticated"]},
  {"status": "invalid", "trace": ["bearer_parsed", "verifier_rejected", "invalid"]},
  {"status": "authenticated", "subject": "demo-learner", "trace": ["bearer_parsed", "verifier_accepted", "authenticated"]}
]
```

Run the checks.

```bash
python3 -m unittest discover -s 02-Security/applied-labs/r49-t043 -p "test_*.py"
```
