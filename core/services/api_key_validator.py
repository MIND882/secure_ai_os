import hashlib
from fastapi import HTTPException, Header
from core.services.db import get_connection


def _hash_api_key(raw_key: str) -> str:
    """
    Never store or compare raw API keys.
    """
    return hashlib.sha256(raw_key.encode()).hexdigest()


def verify_api_key(x_api_key: str = Header(None, alias="X-API-Key")):
    """
    Validates service-to-service API key.
    """

    if not x_api_key:
        raise HTTPException(
            status_code=401,
            detail="API key missing",
        )

    key_hash = _hash_api_key(x_api_key)

    conn = get_connection()
    cur = conn.cursor()

    cur.execute(
        """
        SELECT id, org_id, scopes, is_active
        FROM api_keys
        WHERE key_hash = %s
        """,
        (key_hash,),
    )

    row = cur.fetchone()
    cur.close()
    conn.close()

    if not row:
        raise HTTPException(
            status_code=401,
            detail="Invalid API key",
        )

    service_id, org_id, scopes, is_active = row

    if not is_active:
        raise HTTPException(
            status_code=403,
            detail="API key revoked",
        )

    # Normalized identity object
    return {
        "principal_type": "service",
        "service_id": service_id,
        "org_id": org_id,
        "scopes": scopes or [],
    }
