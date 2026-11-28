# Applied Lab R49-T048: Trace Aggregation — Evaluation Experiment

**Student:** Amrit Sagar (2601010026)  
**Task ID:** R49-T048  
**Curriculum Module:** 11-MCPServerHandsOnLabs/11-Monitoring  

---

## 1. Overview & Pedagogical Purpose

Observability in Model Context Protocol (MCP) servers requires collecting distributed telemetry (start/end events, tool invocations, error reports) and associating them using Correlation IDs / Request IDs.

This applied lab demonstrates:
1. **Request-Level Trace Aggregation:** Grouping heterogeneous event streams by `request_id` to compute end-to-end latency (`duration_ms`), tool usage counts, and terminal statuses.
2. **Incomplete Trace Handling:** Real-world networks or interrupted client sessions frequently produce start events without corresponding termination signals. Rather than falsely attributing a duration of `0ms`, the aggregator marks the request status as `incomplete` with `duration_ms = None`.
3. **Privacy & Prompt Isolation:** Enforcing strict redaction so that prompt texts, user queries, and tool arguments are completely stripped from monitoring reports.
4. **Evaluation Experiment Focus:** Comparing three controlled synthetic batch sizes (Small, Medium, Large) measuring throughput, runtime scaling, and correctness.

---

## 2. Invocation & Test Execution

Run the unit test suite:
```bash
python3 -m unittest discover -s 11-MCPServerHandsOnLabs/11-Monitoring/applied-labs/r49-t048 -p "test_*.py"
```

Run the standalone demonstration & evaluation experiment:
```bash
python3 11-MCPServerHandsOnLabs/11-Monitoring/applied-labs/r49-t048/example.py
```

---

## 3. Fixtures & Expected Metrics

### Input Event Fixtures
- **Request A:** Starts at $t=100\text{ ms}$, executes 2 tool calls (`calculator`, `formatter`), ends at $t=112\text{ ms}$.
  - Expected: `duration_ms = 12`, `tool_call_count = 2`, `status = "success"`.
- **Request B:** Starts at $t=200\text{ ms}$, receives error event at $t=208\text{ ms}$.
  - Expected: `status = "failed"`.
- **Request C:** Starts at $t=300\text{ ms}$, no end event emitted.
  - Expected: `status = "incomplete"`, `duration_ms = None`.

---

## 4. Scope & Limitations
- **Local Simulation:** Aggregates telemetry records in memory; does not require Azure Application Insights or OpenTelemetry collector daemons.
- **Prerequisites:** Python 3 standard library only.
