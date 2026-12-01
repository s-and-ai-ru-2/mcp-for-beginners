# R49-T031 Verification Evidence

- **Branch:** `student/2601010213/R49-T031`
- **Command:** `python3 -m unittest discover -s 11-MCPServerHandsOnLabs/07-Semantic-Search/applied-labs/r49-t031 -p "test_*.py"`
- **Tool Version:** See `tool-versions.txt`

## Inputs, Expected vs Actual

| Case | Input | Expected | Actual |
| :--- | :--- | :--- | :--- |
| Smallest valid | Client `{tools}`, Server `{tools}`, invoke `"tools"` | `status: "ok"`, `dispatched: true` | `status: "ok"`, `dispatched: true` |
| Primary negotiated | Client `{tools, resources}`, Server `{tools, prompts}` | `["tools"]` | `["tools"]` |
| Primary rejected | Invoke `"resources"` on primary session | `status: "rejected"`, `dispatched: false` | `status: "rejected"`, `dispatched: false` |
| Disjoint boundary | Client `{resources}`, Server `{prompts}`, invoke `"resources"` | `status: "rejected"`, `dispatched: false` | `status: "rejected"`, `dispatched: false` |
| Invalid capability | Invoke `""` | `status: "invalid"`, `dispatched: false` | `status: "invalid"`, `dispatched: false` |

Full outputs are saved in `actual-output.json` and `unittest-output.txt`.
