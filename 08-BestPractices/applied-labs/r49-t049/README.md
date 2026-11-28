# Applied Lab R49-T049: Typed Tool Dispatch — Boundary-Case Lesson Extension

**Student:** Amrit Sagar (2601010026)  
**Task ID:** R49-T049  
**Curriculum Module:** 08-BestPractices  

---

## 1. Overview & Pedagogical Purpose

In accordance with MCP Development Best Practices, tool contracts must establish clear, unambiguous validation boundaries.

This applied lab demonstrates:
1. **Explicit Tool Allowlist:** Restricts dispatch to `add` and `multiply`. Any unspecified tool name is rejected with a structured `UNKNOWN_TOOL` error.
2. **Strict Numeric Validation & Boundary Decisions:**
   - **Smallest Valid Inputs:** Handles zeros (`0 + 0 = 0`, `0 * 5 = 0`), negative integers, and near-zero floats.
   - **Boundary Decision 1 (Boolean Rejection):** Rejects boolean inputs (`True`/`False`) with `BOOLEAN_NOT_PERMITTED` because booleans inherit from `int` in Python, which could otherwise silently produce unintended arithmetic results.
   - **Boundary Decision 2 (Non-Finite Float Rejection):** Rejects `NaN` and `Infinity` with `NON_FINITE_NUMERIC` because standard JSON (RFC 8259) does not permit non-finite numbers.
   - **Boundary Decision 3 (Type Mismatch):** Rejects strings with `TYPE_MISMATCH`.
3. **Execution Isolation:** A failed or invalid call halts immediately and is guaranteed never to invoke another tool or secondary fallback.

---

## 2. Invocation & Test Execution

Run the unit test suite:
```bash
python3 -m unittest discover -s 08-BestPractices/applied-labs/r49-t049 -p "test_*.py"
```

Run the standalone demonstration:
```bash
python3 08-BestPractices/applied-labs/r49-t049/example.py
```

---

## 3. Fixtures & Expected Outputs

### Normal Executions
- `add(2, 3)` -> `{"status": "success", "tool": "add", "result": 5}`
- `multiply(2, 3)` -> `{"status": "success", "tool": "multiply", "result": 6}`

### Boundary Executions
- `add(0, 0)` -> `{"status": "success", "tool": "add", "result": 0}`
- `multiply(-5, 4)` -> `{"status": "success", "tool": "multiply", "result": -20}`

### Structured Errors with Boundary Decisions
- **String argument:**  
  Input: `{"tool": "add", "arguments": {"a": "2", "b": 3}}`  
  Output: `{"status": "error", "error": {"code": "TYPE_MISMATCH", "boundary_decision": "..."}}`
- **Unknown tool:**  
  Input: `{"tool": "divide", "arguments": {"a": 4, "b": 2}}`  
  Output: `{"status": "error", "error": {"code": "UNKNOWN_TOOL", "boundary_decision": "..."}}`

---

## 4. Scope & Limitations
- **Local Contract Simulation:** Operates in-memory using Python standard library without requiring external network connections.
- **Prerequisites:** Python 3 standard library.
