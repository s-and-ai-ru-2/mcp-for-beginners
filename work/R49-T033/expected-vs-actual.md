# R49-T033 Verification Evidence

- **Branch:** `student/2601010213/R49-T033`
- **Command:** `python3 -m unittest discover -s 03-GettingStarted/11-simple-auth/applied-labs/r49-t033 -p "test_*.py"`
- **Tool Version:** See `tool-versions.txt`

## Inputs, Expected vs Actual

| Case | Input | Expected | Actual |
| :--- | :--- | :--- | :--- |
| Missing token | `None` | `status: "unauthenticated"`, `subject: null`, verifier not called | `status: "unauthenticated"`, `subject: null`, verifier not called |
| Unknown token | `Bearer fixture-rejected-token` | `status: "invalid"`, `subject: null`, token redacted | `status: "invalid"`, `subject: null`, token redacted |
| Known token | `Bearer fixture-accepted-token` | `status: "authenticated"`, `subject: "learner-2601010213"`, token redacted | `status: "authenticated"`, `subject: "learner-2601010213"`, token redacted |

Full outputs are saved in `actual-output.json` and `unittest-output.txt`.
