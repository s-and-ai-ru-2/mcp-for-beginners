"""
Applied Lab R49-T050: Newline-Delimited Message Framing — Scenario Assessment
Course: System and AI Essentials · NST'26 (RU)
Student: Amrit Sagar (2601010026)

Contract:
- Read newline-delimited local JSON messages from an input stream.
- Preserve request IDs and keep diagnostics strictly on stderr (never stdout).
- Two complete lines yield two valid messages.
- Malformed JSON yields a structured parse failure on stdout and writes diagnostic to stderr.
- Safe framing lab (does not implement full MCP transport/server).
- Scenario assessment:
  * Question 1 (Predict output): Predicting message extraction and ID preservation.
  * Question 2 (Diagnose failure): Diagnosing stdout pollution from unredirected print statements.
  * Question 3 (Boundary policy): Choosing boundary handling for incomplete trailing line fragments.
"""

import io
import json
import sys
from typing import Any, Dict, List, Optional, Tuple


class StdioMessageFramer:
    """Handles newline-delimited framing and stream separation (stdout vs stderr)."""

    PARSE_ERROR_CODE = -32700

    def __init__(self, stdout_stream: Optional[io.StringIO] = None, stderr_stream: Optional[io.StringIO] = None):
        self.stdout = stdout_stream if stdout_stream is not None else io.StringIO()
        self.stderr = stderr_stream if stderr_stream is not None else io.StringIO()

    def process_line(self, raw_line: str) -> Optional[Dict[str, Any]]:
        """Processes a single line, returning parsed message or writing error."""
        line = raw_line.rstrip("\r\n")
        if not line.strip():
            return None

        try:
            parsed = json.loads(line)
            if not isinstance(parsed, dict):
                raise ValueError("Message must be a JSON object")

            # Echo structured message response preserving request ID
            req_id = parsed.get("id")
            response = {
                "jsonrpc": "2.0",
                "id": req_id,
                "result": {"status": "received", "method": parsed.get("method")}
            }
            self.stdout.write(json.dumps(response) + "\n")
            return parsed

        except (json.JSONDecodeError, ValueError) as err:
            # Diagnostic MUST go to stderr, NEVER stdout
            diagnostic = f"[DIAGNOSTIC] JSON parse failure on line: '{line}' ({err})\n"
            self.stderr.write(diagnostic)

            # Protocol error envelope goes to stdout
            error_response = {
                "jsonrpc": "2.0",
                "id": None,
                "error": {
                    "code": self.PARSE_ERROR_CODE,
                    "message": "Parse error: Invalid JSON was received by the server."
                }
            }
            self.stdout.write(json.dumps(error_response) + "\n")
            return None

    def process_stream(self, input_data: str) -> List[Dict[str, Any]]:
        """Splits input data by newline and processes each complete line."""
        valid_messages = []
        lines = input_data.splitlines(keepends=True)
        for line in lines:
            if not line.endswith("\n") and not line.endswith("\r"):
                # Incomplete line boundary: log fragment to stderr
                self.stderr.write(f"[DIAGNOSTIC] Discarding incomplete trailing fragment without newline: '{line}'\n")
                continue
            parsed = self.process_line(line)
            if parsed is not None:
                valid_messages.append(parsed)
        return valid_messages


# -------------------------------------------------------------------------
# Applied Questions: Scenario Assessment
# -------------------------------------------------------------------------
APPLIED_QUESTIONS = {
    "Q1_predict_output": {
        "question": "When two valid newline-terminated JSON messages (IDs 101 and 102) are piped to stdin, what is emitted to stdout?",
        "expected_answer": "Two newline-delimited JSON-RPC responses preserving IDs 101 and 102 with zero diagnostic text.",
        "rationale": "The framing specification requires each complete line to produce a distinct JSON response on stdout while maintaining correlation IDs."
    },
    "Q2_diagnose_failure": {
        "question": "Why does calling standard print('debugging...') inside an MCP stdio tool handler crash the client parser?",
        "expected_answer": "print() defaults to stdout, injecting non-JSON text into the protocol stream and causing client JSON-RPC parse errors.",
        "rationale": "stdout is strictly reserved for valid JSON-RPC frames; all diagnostics and logs must be directed to stderr."
    },
    "Q3_boundary_policy": {
        "question": "What is the boundary policy when an input stream terminates with an unclosed trailing fragment lacking a newline?",
        "expected_answer": "Discard or buffer the fragment until a newline arrives; never parse an incomplete frame as a protocol message.",
        "rationale": "Newline-delimited framing requires the newline sentinel to indicate end-of-frame. Parsing prematurely causes truncation faults."
    }
}


def check_q1_prediction() -> bool:
    """Executable check verifying Q1 output prediction."""
    framer = StdioMessageFramer()
    payload = '{"id": 101, "method": "ping"}\n{"id": 102, "method": "tools/list"}\n'
    msgs = framer.process_stream(payload)
    stdout_lines = framer.stdout.getvalue().strip().split("\n")
    return len(msgs) == 2 and len(stdout_lines) == 2 and json.loads(stdout_lines[0])["id"] == 101 and json.loads(stdout_lines[1])["id"] == 102


def check_q2_diagnosis() -> bool:
    """Executable check verifying Q2 diagnostic stdout pollution."""
    # Demonstrates that stdout polluted with plain string fails JSON decoding
    polluted_stream = "debugging message\n"
    framer = StdioMessageFramer()
    framer.process_stream(polluted_stream)
    stderr_content = framer.stderr.getvalue()
    return "[DIAGNOSTIC]" in stderr_content and "JSON parse failure" in stderr_content


def check_q3_boundary_policy() -> bool:
    """Executable check verifying incomplete trailing fragment policy."""
    fragment_payload = '{"id": 200, "method": "echo"}'  # Missing \n
    framer = StdioMessageFramer()
    msgs = framer.process_stream(fragment_payload)
    stderr_content = framer.stderr.getvalue()
    return len(msgs) == 0 and "Incomplete trailing fragment" in stderr_content or "incomplete" in stderr_content.lower()


if __name__ == "__main__":
    framer = StdioMessageFramer()
    test_stream = (
        '{"id": "req-1", "method": "initialize"}\n'
        '{"id": "req-2", "method": "ping"}\n'
        '{"malformed": json,\n'
    )
    print("Processing sample stream...")
    valid = framer.process_stream(test_stream)
    print("Valid message count:", len(valid))
    print("STDOUT Content:\n", framer.stdout.getvalue())
    print("STDERR Content:\n", framer.stderr.getvalue())
