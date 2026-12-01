# R49-T032 Verification Evidence

- **Branch:** `student/2601010213/R49-T032`
- **Command:** `python3 -m unittest discover -s 11-MCPServerHandsOnLabs/01-Architecture/applied-labs/r49-t032 -p "test_*.py"`
- **Tool Version:** See `tool-versions.txt`

## Inputs, Expected vs Actual

| Case | Direct (`ProtocolCapabilityGate`) | Independent (`independent_negotiate_and_check`) | Expected |
| :--- | :--- | :--- | :--- |
| `negotiated_tools_allowed` | `allowed: true`, `negotiated: ["tools"]` | `allowed: true`, `negotiated: ["tools"]` | Match (`all_agree: true`) |
| `unnegotiated_resources_rejected` | `allowed: false`, `negotiated: ["tools"]` | `allowed: false`, `negotiated: ["tools"]` | Match (`all_agree: true`) |
| `unnegotiated_prompts_rejected` | `allowed: false`, `negotiated: ["tools"]` | `allowed: false`, `negotiated: ["tools"]` | Match (`all_agree: true`) |
| `disjoint_sets_rejected` | `allowed: false`, `negotiated: []` | `allowed: false`, `negotiated: []` | Match (`all_agree: true`) |

Full outputs are saved in `actual-output.json` and `unittest-output.txt`.
