# Applied Lab R49-T022: Typed Tool Dispatch (Boundary-Case Lesson Extension)

Extends `03-GettingStarted/README.md` with a local JSON contract fixture for `add(a, b)` and
`multiply(a, b)` emphasizing smallest valid (`0, 0`), boundary (negative/float, `bool` rejection,
extra keys), and invalid (`UNKNOWN_TOOL`, string `a`, malformed JSON) cases.

## Scope and Limitations (Local Contract Fixture)
- Local Python 3 standard-library fixture only; not a full MCP stdio/HTTP transport server.
- Failed calls return a structured error envelope and never execute any allowlisted tool.

## Run
```bash
python3 -m unittest discover -s 03-GettingStarted/applied-labs/r49-t022 -p "test_*.py"
```

## Expected Output
- `Ran 6 tests ... OK` (exit code 0).
