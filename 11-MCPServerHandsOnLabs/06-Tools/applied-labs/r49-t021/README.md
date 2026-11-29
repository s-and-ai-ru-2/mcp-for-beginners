# Applied Lab R49-T021: Agent-Component Routing (Runnable Concept Example)

This local Python 3 standard-library example extends `11-MCPServerHandsOnLabs/06-Tools/README.md`
by demonstrating deterministic intent routing (`help -> support`, `calculate -> calculator`,
`unknown -> fallback`), priority resolution on ambiguous requests (`calculate_rule` > `help_rule`),
and an auditable `DecisionRecord`.

## Scope and Limitations (Local Simulation)
- Runs completely offline using Python 3 standard library only.
- Uses explicit keyword rules and in-memory handlers to illustrate component boundaries; it does
  not invoke a live LLM, external MCP server, GPU, or network service.

## Run
```bash
python3 -m unittest discover -s 11-MCPServerHandsOnLabs/06-Tools/applied-labs/r49-t021 -p "test_*.py"
```

## Expected Output
- All 6 tests pass (`OK`), confirming `support`, `calculator`, `fallback`, ambiguous priority
  logging, empty input, and `TypeError` on non-string input.
