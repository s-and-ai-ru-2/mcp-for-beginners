"""Local bearer-token authentication boundary with state trace (R49-T033).

This is a bounded, offline Python standard-library simulation of bearer-token
extraction, injected verifier lookup, step-by-step state tracing, and log
redaction. It does not contact Entra, Keycloak, or a live HTTP server.
"""

from __future__ import annotations

from typing import Any, Callable, Optional

TokenVerifier = Callable[[str], Optional[str]]

FIXTURE_TOKENS: dict[str, str] = {
    "fixture-accepted-token": "learner-2601010213",
}


def fixture_verifier(token: str) -> str | None:
    """Deterministic local fixture verifier (no external IdP)."""
    return FIXTURE_TOKENS.get(token)


def authenticate_request(
    auth_header: str | None,
    verifier: TokenVerifier = fixture_verifier,
) -> dict[str, Any]:
    """Authenticate a Bearer header via an injected verifier with redacted trace."""
    trace: list[dict[str, Any]] = []
    audit_logs: list[str] = []

    token: str | None = None
    if isinstance(auth_header, str) and auth_header.startswith("Bearer "):
        candidate = auth_header[len("Bearer ") :].strip()
        if candidate:
            token = candidate

    header_present = token is not None
    trace.append(
        {
            "step": "extract_header",
            "header_present": header_present,
            "token_redacted": True,
        }
    )

    if not header_present:
        audit_logs.append("auth: unauthenticated (missing or empty bearer token)")
        trace.append({"step": "finalize", "status": "unauthenticated", "subject": None})
        return {
            "status": "unauthenticated",
            "subject": None,
            "trace": trace,
            "audit_logs": audit_logs,
        }

    subject = verifier(token)  # type: ignore[arg-type]
    matched = subject is not None
    trace.append(
        {
            "step": "verify_token",
            "verifier_called": True,
            "verifier_matched": matched,
            "subject": subject,
        }
    )

    if not matched:
        audit_logs.append("auth: invalid (unknown bearer token)")
        trace.append({"step": "finalize", "status": "invalid", "subject": None})
        return {
            "status": "invalid",
            "subject": None,
            "trace": trace,
            "audit_logs": audit_logs,
        }

    audit_logs.append(f"auth: authenticated subject={subject}")
    trace.append({"step": "finalize", "status": "authenticated", "subject": subject})
    return {
        "status": "authenticated",
        "subject": subject,
        "trace": trace,
        "audit_logs": audit_logs,
    }


def run_fixture_cases() -> dict[str, Any]:
    """Run missing, unknown, and known bearer-token fixture scenarios."""
    return {
        "missing": authenticate_request(None),
        "unknown": authenticate_request("Bearer fixture-rejected-token"),
        "known": authenticate_request("Bearer fixture-accepted-token"),
    }


if __name__ == "__main__":
    import json

    print(json.dumps(run_fixture_cases(), indent=2))
