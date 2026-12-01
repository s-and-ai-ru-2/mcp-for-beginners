# R49-T034 Verification Evidence

- **Branch:** `student/2601010213/R49-T034`
- **Command:** `python3 -m unittest discover -s 03-GettingStarted/05-stdio-server/applied-labs/r49-t034 -p "test_*.py"`
- **Tool Version:** See `tool-versions.txt`

## Inputs, Expected vs Actual

| Case | Input | Expected | Actual |
| :--- | :--- | :--- | :--- |
| Two valid NDJSON lines | `id: 101`, `id: "req-2"` | 2 `status: "ok"` frames on `stdout`, preserved IDs, empty `stderr` | 2 `status: "ok"` frames on `stdout`, preserved IDs, empty `stderr` |
| Malformed JSON line | `{not-valid-json` | `status: "parse_error"` (`code: -32700`) on `stdout`, 1 diagnostic on `stderr` | `status: "parse_error"` (`code: -32700`) on `stdout`, 1 diagnostic on `stderr` |

Full outputs are saved in `actual-output.json` and `unittest-output.txt`.
