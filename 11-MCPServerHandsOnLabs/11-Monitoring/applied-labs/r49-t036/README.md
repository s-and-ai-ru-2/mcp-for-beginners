# Applied Lab R49-T036 — Trace Aggregation Refactoring

This applied lab extends **Monitoring and Observability** (`11-MCPServerHandsOnLabs/11-Monitoring/README.md`).

## Overview & Lesson Connection

In production MCP systems, observing server requests and tool interactions requires structured telemetry. Traces capture distributed operations across client calls, tool dispatches, and completions. To monitor operational health without leaking sensitive prompt contents into metrics and dashboards, local trace records must be aggregated into privacy-safe summaries.

This lab demonstrates:
1. **Trace aggregation**: Grouping local lifecycle events (`start`, `tool_call`, `end`) by `request_id`.
2. **Metric derivation**: Computing overall duration (ms), total tool calls invoked, and final status (`success` / `error` / `incomplete`).
3. **Incomplete trace handling**: Marking traces missing `end` events as `incomplete` (with `duration_ms: None`) rather than assigning duration zero.
4. **Data privacy**: Filtering out prompt and query contents from aggregated summaries.
5. **Code refactoring**: Progressing from a monolithic baseline to an extracted named responsibility (`TraceSummarizer`), proving behavioral equivalence before and after refactoring.

### Scope and Limitations
This example is a deterministic local Python contract fixture using standard library constructs. It simulates trace record processing without requiring Azure Application Insights, OpenTelemetry collectors, external model providers, or GPU hardware.

## Invocations and Fixtures

Run the example from the repository root:

```bash
python3 11-MCPServerHandsOnLabs/11-Monitoring/applied-labs/r49-t036/example.py
```

Expected output:

```json
{
  "req-A": {
    "duration_ms": 12,
    "tool_call_count": 2,
    "status": "success",
    "incomplete": false
  },
  "req-B": {
    "duration_ms": 10,
    "tool_call_count": 1,
    "status": "error",
    "incomplete": false
  },
  "req-C": {
    "duration_ms": null,
    "tool_call_count": 1,
    "status": "incomplete",
    "incomplete": true
  }
}
```

## Running Automated Checks

Execute unit tests using the standard library `unittest` runner:

```bash
python3 -m unittest discover -s 11-MCPServerHandsOnLabs/11-Monitoring/applied-labs/r49-t036 -p "test_*.py" -v
```
