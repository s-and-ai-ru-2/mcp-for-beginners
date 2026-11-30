# Work through a local request authentication example

This worked example applies the lesson’s authentication boundary to three local requests. The verifier is an injected dictionary lookup for fake tokens. It demonstrates the result of each request and safe audit messages without contacting a server or verifying real credentials.

With no header, the request is unauthenticated, and the verifier is skipped. With `Bearer rejected-fixture`, the local verifier finds no subject and returns an invalid result. With `Bearer accepted-fixture`, it returns `fixture-learner`. The audit record includes one decision label per request and omits both token values. The regression test runs the exact documented command in a new Python process.

Run from the repository root with Python 3. The example uses the standard library.

```bash
python3 02-Security/applied-labs/r49-t045/example.py
```

Expected output

```json
{
  "responses": [
    {
      "status": "unauthenticated"
    },
    {
      "status": "invalid"
    },
    {
      "status": "authenticated",
      "subject": "fixture-learner"
    }
  ],
  "audit": [
    "missing_credential",
    "credential_rejected",
    "identity_verified"
  ]
}
```

Run the checks.

```bash
python3 -m unittest discover -s 02-Security/applied-labs/r49-t045 -p "test_*.py"
```
