# Applied Lab R49-T050: Newline-Delimited Message Framing — Scenario Assessment

**Student:** Amrit Sagar (2601010026)  
**Task ID:** R49-T050  
**Curriculum Module:** 03-GettingStarted/05-stdio-server  

---

## 1. Overview & Pedagogical Purpose

The stdio transport is the core local protocol mechanism of MCP. It operates on two foundational stream separation rules:
1. **Newline-Delimited Framing:** Messages on `stdin` and `stdout` are strictly delimited by `\n` and must not contain embedded newlines.
2. **Stream Separation (`stdout` vs `stderr`):**
   - `stdout` is strictly reserved for valid JSON-RPC protocol frames (responses, notifications).
   - `stderr` is designated for server diagnostics, logs, and human-readable debugging output. Mixing diagnostics into `stdout` corrupts the JSON stream and breaks clients.

---

## 2. Invocation & Test Execution

Run the unit test suite:
```bash
python3 -m unittest discover -s 03-GettingStarted/05-stdio-server/applied-labs/r49-t050 -p "test_*.py"
```

Run the standalone demonstration:
```bash
python3 03-GettingStarted/05-stdio-server/applied-labs/r49-t050/example.py
```

---

## 3. Scenario Assessment: Applied Questions & Answers

### Question 1: Output Prediction
* **Question:** When two valid newline-terminated JSON messages (IDs 101 and 102) are piped to stdin, what is emitted to stdout?
* **Answer:** Two newline-delimited JSON-RPC responses preserving IDs 101 and 102 with zero diagnostic text.
* **Rationale:** The framing specification requires each complete line to produce a distinct JSON response on stdout while maintaining correlation IDs.
* **Executable Check:** `check_q1_prediction()` in `example.py`.

### Question 2: Failure Diagnosis
* **Question:** Why does calling standard `print('debugging...')` inside an MCP stdio tool handler crash the client parser?
* **Answer:** `print()` writes to stdout by default, corrupting the JSON-RPC framing with raw non-JSON text. Diagnostics must be directed to `sys.stderr`.
* **Rationale:** MCP clients expect only valid JSON frames on stdout; any unformatted stdout text triggers JSON parse errors (`-32700`).
* **Executable Check:** `check_q2_diagnosis()` in `example.py`.

### Question 3: Boundary Policy Choice
* **Question:** What is the boundary policy when an input stream terminates with an unclosed trailing fragment lacking a newline?
* **Answer:** Discard or buffer the fragment until a newline arrives; never parse an incomplete frame as a protocol message.
* **Rationale:** Newline-delimited framing requires the newline sentinel to indicate end-of-frame. Parsing prematurely causes truncation faults.
* **Executable Check:** `check_q3_boundary_policy()` in `example.py`.

---

## 4. Scope & Limitations
- **Framing Simulation:** Focuses purely on newline delimiter extraction, JSON parsing, stream separation, and request ID preservation. Does not implement full MCP tool registration or transport server mechanics.
- **Prerequisites:** Python 3 standard library.
