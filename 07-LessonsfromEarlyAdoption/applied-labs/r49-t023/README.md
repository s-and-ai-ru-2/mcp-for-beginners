# Applied Lab R49-T023: Typed Tool Dispatch (Compare Two Approaches)

Extends `07-LessonsfromEarlyAdoption/README.md` by comparing an allowlisted JSON tool dispatcher
(`DirectToolDispatcher`) against an independent expected-result table (`REFERENCE_CASES`) over
identical valid and error inputs (`add(2,3) -> 5`, `multiply(2,3) -> 6`, unknown tool, string `a`).

## Scope and Limitations (Local Contract Fixture)
- Local Python 3 standard-library fixture only; not a full MCP transport implementation.

## Run
```bash
python3 -m unittest discover -s 07-LessonsfromEarlyAdoption/applied-labs/r49-t023 -p "test_*.py"
```

## Expected Output
- `Ran 2 tests ... OK` (verifying all 8 reference-table comparisons + zero-execution on failure).
