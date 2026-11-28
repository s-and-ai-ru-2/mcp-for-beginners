# Applied Lab R49-T047: Typed Tool Dispatch — Failure and Recovery

**Student:** Amrit Sagar (2601010026)  
**Task ID:** R49-T047  
**Curriculum Module:** 11-MCPServerHandsOnLabs/10-Deployment  

---

## 1. Overview & Pedagogical Purpose

When deploying MCP servers to production environments, tool execution must be robust, strictly typed, and isolated against unauthorized or malformed requests.

This applied lab demonstrates:
1. **Explicit Allowlist Enforcement:** Only verified, registered tools (`add`, `multiply`) can be routed. Any unexpected tool identifier returns a structured `UNKNOWN_TOOL` error.
2. **Strict Numeric Validation:** Parameters `a` and `b` must be numeric (`int` or `float`). Strings and booleans are rejected with a structured `TYPE_MISMATCH` error.
3. **Execution Isolation:** A failed dispatch terminates immediately without secondary execution or unpredictable fallback invocations.
4. **Failure and Recovery Flow:** Demonstrating how an MCP client receives structured diagnostics on failure and immediately recovers on the next valid request without needing a server restart.

---

## 2. Invocation & Test Execution

Run the unit test suite:
```bash
python3 -m unittest discover -s 11-MCPServerHandsOnLabs/10-Deployment/applied-labs/r49-t047 -p "test_*.py"
```

Run the standalone demonstration:
```bash
python3 11-MCPServerHandsOnLabs/10-Deployment/applied-labs/r49-t047/example.py
```

---

## 3. Fixtures & Expected Outputs

### Valid Invocations
- Input: `{"tool": "add", "arguments": {"a": 2, "b": 3}}`
  Output: `{"status": "success", "tool": "add", "result": 5}`
- Input: `{"tool": "multiply", "arguments": {"a": 2, "b": 3}}`
  Output: `{"status": "success", "tool": "multiply", "result": 6}`

### Structured Error Cases
- **Unknown Tool:**
  Input: `{"tool": "divide", "arguments": {"a": 10, "b": 2}}`  
  Output: `{"status": "error", "tool": "divide", "error": {"code": "UNKNOWN_TOOL", "message": "Tool 'divide' is not in the allowlist..."}}`

- **Type Mismatch (String Argument):**
  Input: `{"tool": "add", "arguments": {"a": "2", "b": 3}}`  
  Output: `{"status": "error", "tool": "add", "error": {"code": "TYPE_MISMATCH", "message": "Parameter 'a' must be numeric..."}}`

---

## 4. Scope & Limitations
- **Local Contract Fixture:** This lab exercises the dispatch contract and error envelope logic locally. It does not spin up external HTTP/SSE endpoints or cloud container instances.
- **Prerequisites:** Python 3 standard library only.
