# Validate a client launch configuration

The toolkit’s server setup separates the command to launch, its argument array, and its environment settings. This local example checks those inputs and produces a report with environment values redacted. It uses fake configuration data and never launches a process or contacts a server.

The fixture uses command `python`, arguments `["-m", "demo_server"]`, and a named environment entry `DEMO_TOKEN` with a fake value. The command must be nonblank. Arguments must be an array of strings, where each entry is passed as a separate argument. The environment must map explicit names to strings. The report preserves the argument boundaries and shows environment names with a placeholder for each value.

Run from the repository root with Python 3. The example uses the standard library.

```bash
python3 03-GettingStarted/07-aitk/applied-labs/r49-t041/example.py
```

Expected output

```json
{
  "command": "python",
  "args": [
    "-m",
    "demo_server"
  ],
  "env": {
    "DEMO_TOKEN": "[redacted]"
  }
}
```

Run the checks.

```bash
python3 -m unittest discover -s 03-GettingStarted/07-aitk/applied-labs/r49-t041 -p "test_*.py"
```
