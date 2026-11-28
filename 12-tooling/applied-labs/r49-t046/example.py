"""
Applied Lab R49-T046: Client-Configuration Validation & Secret Redaction
Course: System and AI Essentials · NST'26 (RU)
Student: Amrit Sagar (2601010026)

Contract:
- Validates a local server-launch configuration with:
  * command: non-empty string required
  * args: list/array of strings required (single string must fail)
  * env: dictionary of string keys and values
- Generates a redacted summary report where sensitive environment variable
  values are replaced with '[REDACTED]'.
- Safe dry-run: returns summary without launching any process.
- Demonstrates refactoring:
  * Baseline monolithic function: validate_and_summarize_baseline()
  * Refactored version with extracted secret redactor responsibility:
    - ServerConfigValidator
    - SecretRedactor
    - validate_and_summarize()
  * Both implementations maintain before/after contract equivalence.
"""

from typing import Any, Dict, List


class ValidationError(ValueError):
    """Raised when configuration fails schema validation."""
    pass


# -------------------------------------------------------------------------
# Baseline Implementation (Monolithic)
# -------------------------------------------------------------------------
def validate_and_summarize_baseline(config: Dict[str, Any]) -> Dict[str, Any]:
    """
    Monolithic baseline implementation that handles both schema validation
    and secret redaction within a single procedure.
    """
    if not isinstance(config, dict):
        raise ValidationError("Configuration must be a dictionary")

    # Command validation
    command = config.get("command")
    if not command or not isinstance(command, str) or not command.strip():
        raise ValidationError("Missing or invalid 'command': must be a non-empty string")

    # Arguments validation (string is explicitly rejected, must be array/list)
    args = config.get("args")
    if args is not None:
        if isinstance(args, str):
            raise TypeError("'args' must be an array of strings, not a single string")
        if not isinstance(args, (list, tuple)):
            raise TypeError("'args' must be an array/list of strings")
        for idx, arg in enumerate(args):
            if not isinstance(arg, str):
                raise TypeError(f"Argument at index {idx} must be a string, got {type(arg).__name__}")
        sanitized_args = list(args)
    else:
        sanitized_args = []

    # Environment validation and redaction
    env = config.get("env")
    redacted_env = {}
    env_keys: List[str] = []
    if env is not None:
        if not isinstance(env, dict):
            raise TypeError("'env' must be a dictionary of environment variables")
        for k, v in env.items():
            if not isinstance(k, str) or not isinstance(v, str):
                raise TypeError("Environment keys and values must both be strings")
            env_keys.append(k)
            redacted_env[k] = "[REDACTED]"

    return {
        "status": "valid",
        "command": command.strip(),
        "args": sanitized_args,
        "env_keys": env_keys,
        "env": redacted_env,
        "process_launched": False
    }


# -------------------------------------------------------------------------
# Refactored Implementation (Extracted Responsibility)
# -------------------------------------------------------------------------
class SecretRedactor:
    """Extracted responsibility: Secure masking and redaction of sensitive environment keys."""
    
    MASK = "[REDACTED]"

    @classmethod
    def redact_env(cls, env: Dict[str, str]) -> Dict[str, str]:
        """Returns a copy of the dictionary with all string values masked."""
        return {key: cls.MASK for key in env.keys()}


class ServerConfigValidator:
    """Handles schema boundaries and argument verification for MCP launch configurations."""

    @staticmethod
    def validate_command(command: Any) -> str:
        if not command or not isinstance(command, str) or not command.strip():
            raise ValidationError("Missing or invalid 'command': must be a non-empty string")
        return command.strip()

    @staticmethod
    def validate_args(args: Any) -> List[str]:
        if args is None:
            return []
        if isinstance(args, str):
            raise TypeError("'args' must be an array of strings, not a single string")
        if not isinstance(args, (list, tuple)):
            raise TypeError("'args' must be an array/list of strings")
        for idx, arg in enumerate(args):
            if not isinstance(arg, str):
                raise TypeError(f"Argument at index {idx} must be a string, got {type(arg).__name__}")
        return list(args)

    @staticmethod
    def validate_env(env: Any) -> Dict[str, str]:
        if env is None:
            return {}
        if not isinstance(env, dict):
            raise TypeError("'env' must be a dictionary of environment variables")
        for k, v in env.items():
            if not isinstance(k, str) or not isinstance(v, str):
                raise TypeError("Environment keys and values must both be strings")
        return dict(env)


def validate_and_summarize(config: Dict[str, Any]) -> Dict[str, Any]:
    """
    Refactored entrypoint delegating validation to ServerConfigValidator
    and secret masking to SecretRedactor.
    """
    if not isinstance(config, dict):
        raise ValidationError("Configuration must be a dictionary")

    cmd = ServerConfigValidator.validate_command(config.get("command"))
    args = ServerConfigValidator.validate_args(config.get("args"))
    raw_env = ServerConfigValidator.validate_env(config.get("env"))

    # Extracted responsibility call
    redacted_env = SecretRedactor.redact_env(raw_env)

    return {
        "status": "valid",
        "command": cmd,
        "args": args,
        "env_keys": list(raw_env.keys()),
        "env": redacted_env,
        "process_launched": False
    }


if __name__ == "__main__":
    sample_cfg = {
        "command": "npx",
        "args": ["-y", "@modelcontextprotocol/server-memory"],
        "env": {"API_KEY": "secret_abc123", "DEBUG": "true"}
    }
    report = validate_and_summarize(sample_cfg)
    print("Launch Configuration Validation Report:")
    print(report)
