#!/usr/bin/env bash
set -e

echo "=== R49-T046 Automated Verification Check ==="
echo "Date: $(date)"
echo "Tool Versions:"
python3 --version
git --version

echo ""
echo "--- Running Unit Test Suite ---"
python3 -m unittest discover -s 12-tooling/applied-labs/r49-t046 -p "test_*.py" -v

echo ""
echo "--- Verifying Deliberate Failure Detection (Negative Assertion) ---"
# Verify that providing a wrong assertion exits with non-zero status
python3 -c '
import sys
sys.path.insert(0, "12-tooling/applied-labs/r49-t046")
from example import validate_and_summarize

config = {"command": "node", "args": ["index.js"]}
res = validate_and_summarize(config)
# Deliberately test wrong expectation
assert res["command"] == "wrong_command", "Deliberate failure correctly detected"
' 2>/dev/null && { echo "ERROR: Check failed to catch deliberate wrong result"; exit 1; } || { echo "Deliberate wrong assertion exited non-zero as expected (exit code $?)."; }

echo ""
echo "=== All checks for R49-T046 passed successfully! ==="
