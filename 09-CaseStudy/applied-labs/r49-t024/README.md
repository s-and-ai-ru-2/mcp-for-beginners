# Applied Lab R49-T024: Typed Tool Dispatch (Invariant and State Trace)

Extends `09-CaseStudy/README.md` with a traced allowlisted JSON tool dispatcher recording
intermediate state after `parse_json`, `check_allowlist`, `validate_arguments`, and `execute_tool`,
and testing the invariant linking intermediate state to the final result.

## Scope and Limitations (Local Contract Fixture)
- Local Python 3 standard-library fixture only; not a full MCP transport implementation.

## Run
```bash
python3 -m unittest discover -s 09-CaseStudy/applied-labs/r49-t024 -p "test_*.py"
```

## Expected Output
- `Ran 4 tests ... OK` (exit code 0).
