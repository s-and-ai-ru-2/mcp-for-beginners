import json


def summarize_config(config: dict) -> dict:
    """Validate a local launch record and redact its environment values."""
    command = config.get("command")
    if not isinstance(command, str) or not command.strip():
        raise ValueError("command must be a nonblank string")

    args = config.get("args")
    if not isinstance(args, list) or not all(isinstance(arg, str) for arg in args):
        raise ValueError("args must be an array of strings")

    env = config.get("env", {})
    if not isinstance(env, dict) or not all(
        isinstance(key, str) and key.strip() and isinstance(value, str)
        for key, value in env.items()
    ):
        raise ValueError("env must map nonblank names to strings")

    return {
        "command": command,
        "args": args.copy(),
        "env": {key: "[redacted]" for key in env},
    }


if __name__ == "__main__":
    fixture = {
        "command": "python",
        "args": ["-m", "demo_server"],
        "env": {"DEMO_TOKEN": "fake-local-value"},
    }
    print(json.dumps(summarize_config(fixture)))
