# Test a tool contribution with an offline adapter

A tool contribution is easier to review when its input rules can run offline. This fixture keeps the transport-facing dependency behind a callable and uses a local arithmetic adapter. It exercises validation and dispatch without establishing how a real service handles transport, authentication, latency, or retries.

The dispatcher parses local JSON, allows only `add` and `multiply`, and requires finite number arguments `a` and `b`. It calls the injected adapter exactly once for a valid request. Invalid requests never reach the adapter. A simulated runtime failure returns a structured error and triggers no fallback call.

Run from the repository root with Python 3. The example uses the standard library.

```bash
python3 06-CommunityContributions/applied-labs/r49-t044/example.py
```

Expected output

```json
[
  {"result": 5},
  {"result": 6},
  {"error": {"code": "unknown_tool"}},
  {"error": {"code": "invalid_arguments"}}
]
```

Run the checks.

```bash
python3 -m unittest discover -s 06-CommunityContributions/applied-labs/r49-t044 -p "test_*.py"
```
