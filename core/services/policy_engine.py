import httpx

OPA_URL = "http://localhost:8181/v1/data/execution/decision"


class PolicyEngineError(Exception):
    pass


def evaluate_policy(input_doc: dict):
    """
    Calls OPA and returns:
    - decision: allow | deny | require_approval
    - reason: string
    """

    payload = {
        "input": input_doc
    }

    resp = httpx.post(OPA_URL, json=payload, timeout=2)

    if resp.status_code != 200:
        # FAIL-CLOSED
        return "deny", "Policy engine unavailable"

    result = resp.json().get("result")

    if not result:
        return "deny", "Invalid policy response"

    return result["result"], result["reason"]