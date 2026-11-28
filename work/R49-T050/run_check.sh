#!/usr/bin/env bash
set -e

echo "=== R49-T050 Automated Verification Check ==="
echo "Date: $(date)"
echo "Tool Versions:"
python3 --version
git --version

echo ""
echo "--- Running Unit Test Suite ---"
python3 -m unittest discover -s 03-GettingStarted/05-stdio-server/applied-labs/r49-t050 -p "test_*.py" -v

echo ""
echo "--- Verifying Deliberate Failure Detection (Negative Assertion) ---"
python3 -c '
import sys
sys.path.insert(0, "03-GettingStarted/05-stdio-server/applied-labs/r49-t050")
from example import StdioMessageFramer

framer = StdioMessageFramer()
msgs = framer.process_stream("{\"id\": 1}\n")
# Deliberately test wrong expectation
assert len(msgs) == 999, "Deliberate failure correctly detected"
' 2>/dev/null && { echo "ERROR: Check failed to catch deliberate wrong result"; exit 1; } || { echo "Deliberate wrong assertion exited non-zero as expected (exit code $?)."; }

echo ""
echo "=== All checks for R49-T050 passed successfully! ==="
