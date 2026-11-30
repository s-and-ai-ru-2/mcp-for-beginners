"""
Trace Aggregation Applied Lab (R49-T036).

Aggregates local trace records by request ID and reports:
- duration
- tool-call count
- success/failure status
without including prompt contents.
"""
from typing import Dict, Any, List, Optional
import json


FIXTURE_EVENTS = [
    # Request A: 2 tool calls, duration 12ms, success
    {"request_id": "req-A", "event": "start", "timestamp_ms": 1000, "prompt": "Fetch weather for Tokyo"},
    {"request_id": "req-A", "event": "tool_call", "timestamp_ms": 1004, "tool": "get_coordinates"},
    {"request_id": "req-A", "event": "tool_call", "timestamp_ms": 1008, "tool": "get_forecast"},
    {"request_id": "req-A", "event": "end", "timestamp_ms": 1012, "status": "success"},
    # Request B: fails
    {"request_id": "req-B", "event": "start", "timestamp_ms": 2000, "prompt": "Execute invalid query"},
    {"request_id": "req-B", "event": "tool_call", "timestamp_ms": 2005, "tool": "db_query"},
    {"request_id": "req-B", "event": "end", "timestamp_ms": 2010, "status": "error", "error": "QuerySyntaxError"},
    # Request C: missing end event -> incomplete rather than assigned duration 0
    {"request_id": "req-C", "event": "start", "timestamp_ms": 3000, "prompt": "Unfinished analysis"},
    {"request_id": "req-C", "event": "tool_call", "timestamp_ms": 3005, "tool": "process_tokens"},
]


# ---------------------------------------------------------
# 1. Baseline Implementation (Monolithic trace aggregation)
# ---------------------------------------------------------
def aggregate_traces_baseline(events: List[Dict[str, Any]]) -> Dict[str, Dict[str, Any]]:
    """Monolithic baseline: groups events and computes metrics in a single pass."""
    grouped: Dict[str, List[Dict[str, Any]]] = {}
    for ev in events:
        req_id = ev.get("request_id")
        if req_id:
            grouped.setdefault(req_id, []).append(ev)

    results: Dict[str, Dict[str, Any]] = {}
    for req_id, req_events in grouped.items():
        start_ts = None
        end_ts = None
        tool_count = 0
        status = "incomplete"
        incomplete = True

        for ev in req_events:
            ev_type = ev.get("event")
            if ev_type == "start":
                start_ts = ev.get("timestamp_ms")
            elif ev_type == "tool_call":
                tool_count += 1
            elif ev_type == "end":
                end_ts = ev.get("timestamp_ms")
                status = ev.get("status", "unknown")
                incomplete = False

        duration_ms = None
        if not incomplete and start_ts is not None and end_ts is not None:
            duration_ms = end_ts - start_ts

        results[req_id] = {
            "duration_ms": duration_ms,
            "tool_call_count": tool_count,
            "status": status,
            "incomplete": incomplete,
        }
    return results


# ---------------------------------------------------------
# 2. Refactored Implementation (Extracted Responsibility: TraceSummarizer)
# ---------------------------------------------------------
class TraceSummarizer:
    """Named responsibility: Computes metrics for a single request's event series."""

    @staticmethod
    def summarize(events: List[Dict[str, Any]]) -> Dict[str, Any]:
        start_ts: Optional[int] = None
        end_ts: Optional[int] = None
        tool_call_count = 0
        end_status: Optional[str] = None
        has_end_event = False

        for ev in events:
            ev_type = ev.get("event")
            if ev_type == "start":
                start_ts = ev.get("timestamp_ms")
            elif ev_type == "tool_call":
                tool_call_count += 1
            elif ev_type == "end":
                has_end_event = True
                end_ts = ev.get("timestamp_ms")
                end_status = ev.get("status", "unknown")

        incomplete = not has_end_event
        duration_ms: Optional[int] = None
        if not incomplete and start_ts is not None and end_ts is not None:
            duration_ms = end_ts - start_ts

        status = "incomplete" if incomplete else (end_status or "unknown")

        return {
            "duration_ms": duration_ms,
            "tool_call_count": tool_call_count,
            "status": status,
            "incomplete": incomplete,
        }


def aggregate_traces(events: List[Dict[str, Any]]) -> Dict[str, Dict[str, Any]]:
    """Refactored pipeline: groups events and delegates metric extraction to TraceSummarizer."""
    grouped: Dict[str, List[Dict[str, Any]]] = {}
    for ev in events:
        req_id = ev.get("request_id")
        if req_id:
            grouped.setdefault(req_id, []).append(ev)

    return {
        req_id: TraceSummarizer.summarize(req_events)
        for req_id, req_events in grouped.items()
    }


if __name__ == "__main__":
    summary = aggregate_traces(FIXTURE_EVENTS)
    print(json.dumps(summary, indent=2))
