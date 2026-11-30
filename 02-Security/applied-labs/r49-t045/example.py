import json
from typing import Callable, Optional


def authenticate(
    header: Optional[str],
    verify: Callable[[str], Optional[str]],
    audit: Callable[[str], None],
) -> dict:
    """Authenticate a local request and emit a token-free audit event."""
    if header is None or not header.strip():
        audit("missing_credential")
        return {"status": "unauthenticated"}

    parts = header.split()
    if len(parts) != 2 or parts[0].lower() != "bearer":
        audit("malformed_credential")
        return {"status": "invalid"}

    subject = verify(parts[1])
    if subject is None:
        audit("credential_rejected")
        return {"status": "invalid"}

    audit("identity_verified")
    return {"status": "authenticated", "subject": subject}


if __name__ == "__main__":
    identities = {"accepted-fixture": "fixture-learner"}
    audit = []
    headers = [None, "Bearer rejected-fixture", "Bearer accepted-fixture"]
    responses = [authenticate(header, identities.get, audit.append) for header in headers]
    print(json.dumps({"responses": responses, "audit": audit}))
