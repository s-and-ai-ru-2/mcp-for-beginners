import json
from typing import Callable, Optional


def authenticate(
    header: Optional[str], verify: Callable[[str], Optional[str]]
) -> dict:
    """Return the outcome and a trace containing only decision labels."""
    if header is None or not header.strip():
        return {
            "status": "unauthenticated",
            "trace": ["header_missing", "verification_skipped", "unauthenticated"],
        }

    parts = header.split()
    if len(parts) != 2 or parts[0].lower() != "bearer":
        return {
            "status": "invalid",
            "trace": ["header_invalid", "verification_skipped", "invalid"],
        }

    subject = verify(parts[1])
    if subject is None:
        return {
            "status": "invalid",
            "trace": ["bearer_parsed", "verifier_rejected", "invalid"],
        }
    return {
        "status": "authenticated",
        "subject": subject,
        "trace": ["bearer_parsed", "verifier_accepted", "authenticated"],
    }


if __name__ == "__main__":
    identities = {"known-demo-token": "demo-learner"}
    headers = [None, "Bearer unknown-demo-token", "Bearer known-demo-token"]
    print(json.dumps([authenticate(header, identities.get) for header in headers]))
