# Applied Lab R49-T046: Client-Configuration Validation & Secret Redaction

**Student:** Amrit Sagar (2601010026)  
**Task ID:** R49-T046  
**Curriculum Module:** 12-tooling  

---

## 1. Overview & Pedagogical Purpose

In Model Context Protocol (MCP) ecosystems, client hosts (such as developer environments, AI toolkits, and agent harnesses) configure and launch local MCP server processes using structured definitions (e.g. JSON configuration files).

This applied lab demonstrates two fundamental engineering requirements before spawning any server process:
1. **Schema & Argument Boundary Enforcement:** Preventing invalid invocations (missing command, string arguments that can lead to shell injection vulnerabilities or parsing bugs).
2. **Secret Redaction:** Ensuring environment variables holding sensitive API tokens, secrets, or database URLs are masked in diagnostic outputs and logs without dropping keys.
3. **Safe Dry-Run:** Producing an auditable summary without actually executing the underlying process.

### Refactoring Focus: Extracting a Single Named Responsibility
- **Baseline:** A monolithic validator that validates the dictionary and inlines string redaction.
- **Refactored:** Extracts secret redaction into a dedicated `SecretRedactor` class and input validation into `ServerConfigValidator`. Both implementations are verified to produce identical results on test fixtures.

---

## 2. Invocation & Test Execution

Run the unit test suite:
```bash
python3 -m unittest discover -s 12-tooling/applied-labs/r49-t046 -p "test_*.py"
```

Direct script execution:
```bash
python3 12-tooling/applied-labs/r49-t046/example.py
```

---

## 3. Fixture & Expected Output

### Input Fixture
```json
{
  "command": "python3",
  "args": ["-m", "mcp_server", "--port", "5000"],
  "env": {
    "AUTH_TOKEN": "super_secret_token_xyz987",
    "DATABASE_URL": "postgres://user:pass@localhost:5432/db",
    "ENV": "production"
  }
}
```

### Expected Output Report
```json
{
  "status": "valid",
  "command": "python3",
  "args": ["-m", "mcp_server", "--port", "5000"],
  "env_keys": ["AUTH_TOKEN", "DATABASE_URL", "ENV"],
  "env": {
    "AUTH_TOKEN": "[REDACTED]",
    "DATABASE_URL": "[REDACTED]",
    "ENV": "[REDACTED]"
  },
  "process_launched": false
}
```

---

## 4. Scope & Limitations
- **Local Pure-Python Simulation:** This lab validates and redacts launch specifications in memory. It intentionally does **not** spawn subprocesses, download LLMs, or contact external cloud services.
- **Prerequisites:** Python 3 standard library only.
