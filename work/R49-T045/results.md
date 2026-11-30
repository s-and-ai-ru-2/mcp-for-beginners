# Work through a local request authentication example verification

Tools used were Python 3.15.2, standard library unittest, and git version 2.56.1.

## Inputs and expected output

With no header, the request is unauthenticated, and the verifier is skipped. With `Bearer rejected-fixture`, the local verifier finds no subject and returns an invalid result. With `Bearer accepted-fixture`, it returns `fixture-learner`. The audit record includes one decision label per request and omits both token values. The regression test runs the exact documented command in a new Python process.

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

## Actual output

`python3 02-Security/applied-labs/r49-t045/example.py`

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

## Test result

`python3 -m unittest discover -s 02-Security/applied-labs/r49-t045 -p "test_*.py" -v`

The test suite exited 0.

```text
test_exact_documented_example (test_example.WorkedExampleTests.test_exact_documented_example) ... ok
test_missing_and_malformed_credentials_skip_verification (test_example.WorkedExampleTests.test_missing_and_malformed_credentials_skip_verification) ... ok

----------------------------------------------------------------------
Ran 2 tests in 0.017s

OK
```

## Deliberate failure

Changed `audit("credential_rejected")` to `audit("identity_verified")` in a temporary copy. The test suite exited 1.

```text
FAIL: test_exact_documented_example (test_example.WorkedExampleTests.test_exact_documented_example)
AssertionError: {'res[137 chars]ssing_credential', 'identity_verified', 'identity_verified']} != {'res[137 chars]ssing_credential', 'credential_rejected', 'identity_verified']}
FAILED (failures=1)
```
