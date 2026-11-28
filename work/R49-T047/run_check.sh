#!/usr/bin/env bash
set -e

echo "=== R49-T047 Automated Verification Check ==="
echo "Date: $(date)"
echo "Tool Versions:"
python3 --version
git --version

echo ""
echo "--- Running Unit Test Suite ---"
python3 -m unittest discover -s 11-MCPServerHandsOnLabs/10-Deployment/applied-labs/r49-t047 -p "test_*.py" -v

echo ""
echo "--- Verifying Deliberate Failure Detection (Negative Assertion) ---"
python3 -c '
import sys
sys.path.insert(0, "11-MCPServerHandsOnLabs/10-Deployment/applied-labs/r49-t047")
from example import ToolDispatcher

dispatcher = ToolDispatcher()
res = dispatcher.dispatch({"tool": "add", "arguments": {"a": 2, "b": 3}})
# Deliberately test wrong expectation
assert res["result"] == 999, "Deliberate failure correctly detected"
' 2>/dev/null && { echo "ERROR: Check failed to catch deliberate wrong result"; exit 1; } || { echo "Deliberate wrong assertion exited non-zero as expected (exit code $?)."; }

echo ""
echo "=== All checks for R49-T047 passed successfully! ==="
