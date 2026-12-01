"""Unit tests for R49-T034 newline-delimited framing and stdout/stderr separation."""

from __future__ import annotations

import unittest

from example import LocalMemoryTransportAdapter, process_framed_stream, run_fixture_cases


class TestStdioFramingAdapter(unittest.TestCase):
    def test_two_complete_lines_yield_two_messages_preserving_ids(self) -> None:
        raw = (
            '{"jsonrpc": "2.0", "id": 1, "method": "initialize"}\n'
            '{"jsonrpc": "2.0", "id": "abc-2", "method": "tools/list"}\n'
        )
        adapter = LocalMemoryTransportAdapter(raw)
        frames = process_framed_stream(adapter)
        self.assertEqual(len(frames), 2)
        self.assertEqual(adapter.stdout_lines()[0]["id"], 1)
        self.assertEqual(adapter.stdout_lines()[1]["id"], "abc-2")
        self.assertEqual(adapter.stderr_lines(), [])

    def test_malformed_json_yields_parse_error_and_stderr_diagnostic(self) -> None:
        adapter = LocalMemoryTransportAdapter("{broken-json\n")
        diagnostics: list[str] = []
        frames = process_framed_stream(adapter, on_diagnostic=diagnostics.append)

        self.assertEqual(len(frames), 1)
        self.assertEqual(frames[0]["status"], "parse_error")
        self.assertEqual(frames[0]["error"]["code"], -32700)
        self.assertEqual(len(adapter.stderr_lines()), 1)
        self.assertIn("parse failure", adapter.stderr_lines()[0])
        self.assertEqual(len(diagnostics), 1)

        # Ensure diagnostics never leak into stdout protocol frames
        for frame in adapter.stdout_lines():
            self.assertNotIn("diagnostic:", str(frame))

    def test_fixture_cases_output(self) -> None:
        summary = run_fixture_cases()
        self.assertEqual(len(summary["stdout_frames"]), 3)
        self.assertEqual(summary["stdout_frames"][0]["id"], 101)
        self.assertEqual(summary["stdout_frames"][1]["id"], "req-2")
        self.assertEqual(summary["stdout_frames"][2]["status"], "parse_error")
        self.assertEqual(len(summary["stderr_diagnostics"]), 1)


if __name__ == "__main__":
    unittest.main()
