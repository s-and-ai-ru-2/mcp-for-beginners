"""
Applied Lab R49-T048: Trace Aggregation — Evaluation Experiment
Course: System and AI Essentials · NST'26 (RU)
Student: Amrit Sagar (2601010026)

Contract:
- Aggregate local trace records by request ID.
- Report metrics per request: duration (ms), tool-call count, and status (success/failed/incomplete).
- Privacy: Exclude prompt contents, user queries, and tool payloads from the aggregated report.
- Test Fixture Requirements:
  * Request A has two tool calls and duration 12ms.
  * Request B fails (status == 'failed').
  * Incomplete traces (missing end event) are marked status == 'incomplete'
    with duration None, NOT assigned duration 0.
- Contribution Focus: Compare three small controlled configurations / input sizes,
  evaluating aggregation throughput and correctness trade-offs without external dependencies.
"""

import time
from typing import Any, Dict, List, Optional


class TraceAggregator:
    """Aggregates raw MCP observability events into structured request trace summaries."""

    PROMPT_FIELDS = {"prompt", "query", "user_message", "payload", "arguments", "messages"}

    @classmethod
    def aggregate(cls, events: List[Dict[str, Any]]) -> Dict[str, Dict[str, Any]]:
        """
        Aggregates a stream of raw telemetry events into request-level metrics.
        Guarantees that prompt/content fields are excluded.
        """
        records: Dict[str, Dict[str, Any]] = {}

        for event in events:
            req_id = event.get("request_id")
            if not req_id:
                continue

            if req_id not in records:
                records[req_id] = {
                    "request_id": req_id,
                    "start_time": None,
                    "end_time": None,
                    "has_error": False,
                    "error_message": None,
                    "tool_calls": set(),
                }

            rec = records[req_id]
            event_type = event.get("event")
            timestamp = event.get("timestamp_ms")

            if event_type == "request_start":
                rec["start_time"] = timestamp
            elif event_type == "request_end":
                rec["end_time"] = timestamp
            elif event_type == "request_error":
                rec["has_error"] = True
                rec["error_message"] = event.get("error")
                if rec["end_time"] is None and timestamp is not None:
                    rec["end_time"] = timestamp
            elif event_type in ("tool_call", "tool_call_start"):
                tool_id = event.get("tool_call_id") or f"{event.get('tool')}_{len(rec['tool_calls'])}"
                rec["tool_calls"].add(tool_id)

        # Build final aggregated report
        summary: Dict[str, Dict[str, Any]] = {}
        for req_id, rec in records.items():
            tool_count = len(rec["tool_calls"])
            start_t = rec["start_time"]
            end_t = rec["end_time"]

            if rec["has_error"]:
                status = "failed"
                duration_ms = (end_t - start_t) if (start_t is not None and end_t is not None) else None
            elif start_t is not None and end_t is not None:
                status = "success"
                duration_ms = end_t - start_t
            else:
                # Crucial boundary requirement: Missing end events must be marked 'incomplete', NEVER duration 0
                status = "incomplete"
                duration_ms = None

            summary[req_id] = {
                "request_id": req_id,
                "status": status,
                "tool_call_count": tool_count,
                "duration_ms": duration_ms,
            }

        return summary


def run_evaluation_experiment() -> Dict[str, Any]:
    """
    Compares three small controlled input sizes (Small, Medium, Large)
    to evaluate trace aggregation performance and correctness.
    """
    configs = {
        "Small": {"num_requests": 5, "events_per_req": 4},
        "Medium": {"num_requests": 25, "events_per_req": 4},
        "Large": {"num_requests": 100, "events_per_req": 4},
    }

    results = {}
    for name, cfg in configs.items():
        # Generate synthetic trace events
        synthetic_events = []
        for i in range(cfg["num_requests"]):
            rid = f"exp-{name}-{i}"
            synthetic_events.append({"request_id": rid, "event": "request_start", "timestamp_ms": 100})
            synthetic_events.append({"request_id": rid, "event": "tool_call", "tool": "search", "tool_call_id": f"tc-{i}-1"})
            synthetic_events.append({"request_id": rid, "event": "tool_call", "tool": "fetch", "tool_call_id": f"tc-{i}-2"})
            synthetic_events.append({"request_id": rid, "event": "request_end", "timestamp_ms": 115})

        t0 = time.perf_counter()
        aggregated = TraceAggregator.aggregate(synthetic_events)
        elapsed_us = (time.perf_counter() - t0) * 1_000_000

        results[name] = {
            "total_requests": cfg["num_requests"],
            "total_events": len(synthetic_events),
            "elapsed_microseconds": round(elapsed_us, 2),
            "all_success": all(r["status"] == "success" for r in aggregated.values()),
            "expected_tool_count_per_req": 2,
        }

    return results


if __name__ == "__main__":
    sample_events = [
        {"request_id": "req-A", "event": "request_start", "timestamp_ms": 100, "prompt": "User query"},
        {"request_id": "req-A", "event": "tool_call", "tool": "calc", "tool_call_id": "call-1"},
        {"request_id": "req-A", "event": "tool_call", "tool": "format", "tool_call_id": "call-2"},
        {"request_id": "req-A", "event": "request_end", "timestamp_ms": 112},

        {"request_id": "req-B", "event": "request_start", "timestamp_ms": 200},
        {"request_id": "req-B", "event": "request_error", "error": "Connection timeout", "timestamp_ms": 205},

        {"request_id": "req-C", "event": "request_start", "timestamp_ms": 300},
        # req-C has no end event -> incomplete
    ]

    report = TraceAggregator.aggregate(sample_events)
    print("Aggregated Observability Report:")
    for k, v in report.items():
        print(f"  {k}: {v}")

    print("\nEvaluation Experiment Results:")
    exp_res = run_evaluation_experiment()
    for cfg, stats in exp_res.items():
        print(f"  {cfg}: {stats}")
