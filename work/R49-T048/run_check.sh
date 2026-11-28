#!/usr/bin/env bash
set -e

echo "=== R49-T048 Automated Verification Check ==="
echo "Date: $(date)"
echo "Tool Versions:"
python3 --version
git --version

echo ""
echo "--- Running Unit Test Suite ---"
python3 -m unittest discover -s 11-MCPServerHandsOnLabs/11-Monitoring/applied-labs/r49-t048 -p "test_*.py" -v

echo ""
echo "--- Verifying Deliberate Failure Detection (Negative Assertion) ---"
python3 -c '
import sys
sys.path.insert(0, "11-MCPServerHandsOnLabs/11-Monitoring/applied-labs/r49-t048")
from example import TraceAggregator

events = [
    {"request_id": "req-X", "event": "request_start", "timestamp_ms": 10},
    {"request_id": "req-X", "event": "request_end", "timestamp_ms": 20}
]
res = TraceAggregator.aggregate(events)
# Deliberately test wrong expectation
assert res["req-X"]["duration_ms"] == 9999, "Deliberate failure correctly detected"
' 2>/dev/null && { echo "ERROR: Check failed to catch deliberate wrong result"; exit 1; } || { echo "Deliberate wrong assertion exited non-zero as expected (exit code $?)."; }

echo ""
echo "=== All checks for R49-T048 passed successfully! ==="
