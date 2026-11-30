# Trace a local bearer-token decision verification

Tools used were Python 3.15.2, standard library unittest, and git version 2.56.1.

## Inputs and expected output

The worked inputs are an absent header, `Bearer unknown-demo-token`, and `Bearer known-demo-token`. Only a well-formed bearer header reaches the verifier. The trace records the outcome of parsing, verification, and the identity decision using labels only. A subject is present exactly when verification accepts the token, and the final trace event agrees with the returned status.

```json
[
  {"status": "unauthenticated", "trace": ["header_missing", "verification_skipped", "unauthenticated"]},
  {"status": "invalid", "trace": ["bearer_parsed", "verifier_rejected", "invalid"]},
  {"status": "authenticated", "subject": "demo-learner", "trace": ["bearer_parsed", "verifier_accepted", "authenticated"]}
]
```

## Actual output

`python3 02-Security/applied-labs/r49-t043/example.py`

```json
[
  {"status": "unauthenticated", "trace": ["header_missing", "verification_skipped", "unauthenticated"]},
  {"status": "invalid", "trace": ["bearer_parsed", "verifier_rejected", "invalid"]},
  {"status": "authenticated", "subject": "demo-learner", "trace": ["bearer_parsed", "verifier_accepted", "authenticated"]}
]
```

## Test result

`python3 -m unittest discover -s 02-Security/applied-labs/r49-t043 -p "test_*.py" -v`

The test suite exited 0.

```text
test_trace_invariant_and_returned_identity (test_example.AuthenticationTraceTests.test_trace_invariant_and_returned_identity) ... ok

----------------------------------------------------------------------
Ran 1 test in 0.000s

OK
```

## Deliberate failure

Changed `"bearer_parsed", "verifier_rejected", "invalid"` to `"bearer_parsed", "verifier_accepted", "invalid"` in a temporary copy. The test suite exited 1.

```text
FAIL: test_trace_invariant_and_returned_identity (test_example.AuthenticationTraceTests.test_trace_invariant_and_returned_identity) (header='Bearer unknown-demo-token')
AssertionError: Lists differ: ['bearer_parsed', 'verifier_accepted', 'invalid'] != ['bearer_parsed', 'verifier_rejected', 'invalid']
FAILED (failures=1)
```
