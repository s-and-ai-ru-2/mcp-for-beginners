# R49-T030: Typed tool dispatch — scenario assessment verification

Tools used: Python 3.9.6, Python standard library `unittest`, and git version 2.54.0 (Apple Git-157).

## Lesson alignment and simplification boundary

- Illustrates `09-CaseStudy/README.md` around strict tool-name allowlisting, numeric argument schema validation, dispatch isolation on failure, and structured error envelopes, paired with three scenario-assessment questions (output prediction, failure diagnosis, and boundary-policy choice).
- Simplification stops at a local Python 3 standard-library JSON fixture (`FIXTURE_CALLS`): no MCP `stdio`/HTTP transport, no Azure or external APIs, and no claims about real hardware, cloud services, or trained-model performance.

## Inputs and expected output

Fixture inputs (`FIXTURE_CALLS`):
- `{"tool": "add", "arguments": {"a": 2, "b": 3}}` -> `5`
- `{"tool": "multiply", "arguments": {"a": 2, "b": 3}}` -> `6`
- `{"tool": "delete_table", "arguments": {"a": 2, "b": 3}}` -> `unknown_tool`
- `{"tool": "add", "arguments": {"a": "2", "b": 3}}` -> `invalid_arguments`

Expected output matches actual output below.

## Actual output

Command: `python3 09-CaseStudy/applied-labs/r49-t030/example.py`

```json
{
  "mode": "local_contract_fixture",
  "executed_tools": [
    "add",
    "multiply"
  ],
  "results": [
    {
      "ok": true,
      "tool": "add",
      "result": 5
    },
    {
      "ok": true,
      "tool": "multiply",
      "result": 6
    },
    {
      "ok": false,
      "tool": "delete_table",
      "error": {
        "code": "unknown_tool",
        "message": "Tool 'delete_table' is not in the allowlist."
      }
    },
    {
      "ok": false,
      "tool": "add",
      "error": {
        "code": "invalid_arguments",
        "message": "Argument 'a' must be a finite number (int or float, not bool or str)."
      }
    }
  ]
}
```

## Automated test result

Command: `python3 -m unittest discover -s 09-CaseStudy/applied-labs/r49-t030 -p "test_*.py" -v`

Exit code: `0`

```text
test_exact_documented_example_and_lesson_agreement (test_example.ScenarioAssessmentTests) ... ok
test_question_1_predict_output (test_example.ScenarioAssessmentTests) ... ok
test_question_2_diagnose_failure (test_example.ScenarioAssessmentTests) ... ok
test_question_3_choose_boundary_policy (test_example.ScenarioAssessmentTests) ... ok

----------------------------------------------------------------------
Ran 4 tests in 0.018s

OK
```

## Deliberate failure check

In a temporary copy, changed `_tool_multiply` from `return a * b` to `return a + b`.

Exit code: `1`

```text
test_exact_documented_example_and_lesson_agreement (test_example.ScenarioAssessmentTests) ... FAIL
test_question_1_predict_output (test_example.ScenarioAssessmentTests) ... FAIL
test_question_2_diagnose_failure (test_example.ScenarioAssessmentTests) ... ok
test_question_3_choose_boundary_policy (test_example.ScenarioAssessmentTests) ... FAIL

----------------------------------------------------------------------
Ran 4 tests in 0.019s

FAILED (failures=3)
```
