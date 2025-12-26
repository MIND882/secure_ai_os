import requests

from .errors import (
    AuthError,
    PolicyDenied,
    SandboxError,
    NetworkError,
    SecureAIError,
)


class SecureAIClient:
    def __init__(self, base_url: str, access_token: str, timeout: int = 5):
        self.base_url = base_url.rstrip("/")
        self.access_token = access_token
        self.timeout = timeout

    def execute(self, action_type: str, resource: str, payload: dict | None = None):
        url = f"{self.base_url}/execute"

        headers = {
            "Authorization": f"Bearer {self.access_token}",
            "Content-Type": "application/json",
        }

        body = {
            "action_type": action_type,
            "resource": resource,
            "payload": payload or {},
        }

        try:
            resp = requests.post(
                url,
                json=body,
                headers=headers,
                timeout=self.timeout,
            )
        except requests.RequestException as exc:
            raise NetworkError("Secure AI Core unreachable") from exc

        # ---- AUTH FAIL ----
        if resp.status_code in (401, 403):
            raise AuthError("Authentication failed", code="AUTH_FAIL")

        data = resp.json()
        decision = data.get("decision")

        # ---- DENIED PATH ----
        if decision == "DENIED":
            reason = data.get("reason", "Request denied")
            code = data.get("reason_code")

            if code == "POLICY_DENY":
                raise PolicyDenied(reason, code=code)

            if code == "SANDBOX_FAIL":
                raise SandboxError(reason, code=code)

            # fallback (future-proof)
            raise SecureAIError(reason, code=code)

        # ---- ALLOWED PATH ----
        if decision == "ALLOWED":
            return data

        # ---- INVALID RESPONSE ----
        raise SecureAIError("Invalid response from Secure AI Core")
