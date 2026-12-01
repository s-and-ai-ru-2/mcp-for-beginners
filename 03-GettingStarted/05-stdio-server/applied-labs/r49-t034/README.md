# R49-T034: Newline-Delimited Message Framing — Offline Service Adapter

**Status:** Simulated / offline Python standard-library framing lab (not a complete MCP server).

## How This Illustrates the Lesson

MCP over `stdio` exchanges newline-delimited JSON messages on `stdin`/`stdout` while keeping human-readable diagnostics on `stderr`. This lab puts stream I/O behind `TransportAdapter` and supplies `LocalMemoryTransportAdapter`:
- Two complete NDJSON lines yield two structured responses with preserved request `id`s (`101`, `"req-2"`).
- Malformed JSON yields a structured `parse_error` (`-32700`) on `stdout` and writes a diagnostic line to `stderr`.

### What This Mock Does Not Establish

- Does not test OS-level pipe buffering, partial chunk reads across `os.read()`, child-process lifecycle signals (`SIGTERM`/`EOF`), or real MCP Inspector subprocess integration.

## Invocation & Expected Output

```bash
python3 03-GettingStarted/05-stdio-server/applied-labs/r49-t034/example.py
```

Expected output: 3 `stdout_frames` (two `"ok"` frames with preserved IDs, one `"parse_error"` frame) and 1 `stderr_diagnostics` entry.

## Automated Check

```bash
python3 -m unittest discover -s 03-GettingStarted/05-stdio-server/applied-labs/r49-t034 -p "test_*.py"
```
