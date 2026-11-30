# Validate a client launch configuration verification

Tools used were Python 3.15.2, standard library unittest, and git version 2.56.1.

## Inputs and expected output

The fixture uses command `python`, arguments `["-m", "demo_server"]`, and a named environment entry `DEMO_TOKEN` with a fake value. The command must be nonblank. Arguments must be an array of strings, where each entry is passed as a separate argument. The environment must map explicit names to strings. The report preserves the argument boundaries and shows environment names with a placeholder for each value.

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

## Actual output

`python3 03-GettingStarted/07-aitk/applied-labs/r49-t041/example.py`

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

## Test result

`python3 -m unittest discover -s 03-GettingStarted/07-aitk/applied-labs/r49-t041 -p "test_*.py" -v`

The test suite exited 0.

```text
test_empty_args_and_optional_environment (test_example.ConfigurationTests.test_empty_args_and_optional_environment) ... ok
test_missing_or_blank_command_fails (test_example.ConfigurationTests.test_missing_or_blank_command_fails) ... ok
test_string_args_and_invalid_environment_fail (test_example.ConfigurationTests.test_string_args_and_invalid_environment_fail) ... ok
test_valid_config_preserves_boundaries_and_redacts (test_example.ConfigurationTests.test_valid_config_preserves_boundaries_and_redacts) ... ok

----------------------------------------------------------------------
Ran 4 tests in 0.000s

OK
```

## Deliberate failure

Changed `"env": {key: "[redacted]" for key in env}` to `"env": env.copy()` in a temporary copy. The test suite exited 1.

```text
FAIL: test_valid_config_preserves_boundaries_and_redacts (test_example.ConfigurationTests.test_valid_config_preserves_boundaries_and_redacts)
AssertionError: {'com[44 chars]'], 'env': {'DEMO_TOKEN': 'fake-local-value', 'OTHER': ''}} != {'com[44 chars]'], 'env': {'DEMO_TOKEN': '[redacted]', 'OTHER': '[redacted]'}}
FAILED (failures=1)
```
