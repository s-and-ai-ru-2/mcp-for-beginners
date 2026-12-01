"""Newline-delimited JSON framing with offline transport adapter (R49-T034).

This is a bounded, offline Python standard-library framing lab, not a complete
MCP server. It puts stream I/O behind a callable TransportAdapter interface and
supplies a deterministic in-memory adapter.
"""

from __future__ import annotations

import io
import json
from typing import Any, Callable, Protocol


class TransportAdapter(Protocol):
    """Callable stream interface separating protocol stdout from diagnostic stderr."""

    def read_lines(self) -> list[str]: ...
    def write_stdout(self, line: str) -> None: ...
    def write_stderr(self, line: str) -> None: ...


class LocalMemoryTransportAdapter:
    """Deterministic offline adapter backed by in-memory StringIO streams."""

    def __init__(self, raw_input: str) -> None:
        self._input = raw_input
        self.stdout_buf = io.StringIO()
        self.stderr_buf = io.StringIO()

    def read_lines(self) -> list[str]:
        return self._input.splitlines()

    def write_stdout(self, line: str) -> None:
        self.stdout_buf.write(line + "\n")

    def write_stderr(self, line: str) -> None:
        self.stderr_buf.write(line + "\n")

    def stdout_lines(self) -> list[dict[str, Any]]:
        return [json.loads(line) for line in self.stdout_buf.getvalue().splitlines() if line.strip()]

    def stderr_lines(self) -> list[str]:
        return [line for line in self.stderr_buf.getvalue().splitlines() if line.strip()]


def process_framed_stream(
    adapter: TransportAdapter,
    on_diagnostic: Callable[[str], None] | None = None,
) -> list[dict[str, Any]]:
    """Read NDJSON frames, preserve request IDs on stdout, and route diagnostics to stderr."""
    results: list[dict[str, Any]] = []
    for line_no, raw_line in enumerate(adapter.read_lines(), start=1):
        stripped = raw_line.strip()
        if not stripped:
            continue
        try:
            payload = json.loads(stripped)
            if not isinstance(payload, dict):
                raise ValueError("Frame must be a JSON object")
            frame = {
                "jsonrpc": "2.0",
                "id": payload.get("id"),
                "status": "ok",
                "method": payload.get("method"),
            }
            adapter.write_stdout(json.dumps(frame))
            results.append(frame)
        except (json.JSONDecodeError, ValueError) as exc:
            err_frame = {
                "jsonrpc": "2.0",
                "id": None,
                "status": "parse_error",
                "error": {"code": -32700, "message": "Malformed JSON frame"},
            }
            diag = f"diagnostic: line {line_no} parse failure ({type(exc).__name__})"
            adapter.write_stdout(json.dumps(err_frame))
            adapter.write_stderr(diag)
            if on_diagnostic is not None:
                on_diagnostic(diag)
            results.append(err_frame)
    return results


def run_fixture_cases() -> dict[str, Any]:
    """Run two valid lines plus a malformed JSON line through the local adapter."""
    sample_stream = "\n".join(
        [
            '{"jsonrpc": "2.0", "id": 101, "method": "tools/list"}',
            '{"jsonrpc": "2.0", "id": "req-2", "method": "tools/call"}',
            "{not-valid-json",
        ]
    )
    adapter = LocalMemoryTransportAdapter(sample_stream)
    process_framed_stream(adapter)
    return {
        "stdout_frames": adapter.stdout_lines(),
        "stderr_diagnostics": adapter.stderr_lines(),
    }


if __name__ == "__main__":
    print(json.dumps(run_fixture_cases(), indent=2))
