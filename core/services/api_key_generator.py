import secrets
import hashlib
from core.services.db import get_connection


API_KEY_PREFIX = "sk_live_"


def _hash_key(raw_key: str) -> str:
    return hashlib.sha256(raw_key.encode()).hexdigest()


def generate_api_key(
    *,
    org_id: int,
    name: str = None,
    scopes: list[str] | None = None,
) -> dict:
    """
    Generates a new API key.
    Raw key is returned ONCE.
    """

    raw_key = API_KEY_PREFIX + secrets.token_urlsafe(32)
    key_hash = _hash_key(raw_key)

    conn = get_connection()
    cur = conn.cursor()

    cur.execute(
        """
        INSERT INTO api_keys (key_hash, org_id, name, scopes)
        VALUES (%s, %s, %s, %s)
        RETURNING id, created_at
        """,
        (
            key_hash,
            org_id,
            name,
            scopes or [],
        ),
    )

    key_id, created_at = cur.fetchone()
    conn.commit()

    cur.close()
    conn.close()

    return {
        "api_key": raw_key,   # ⚠️ show ONCE
        "key_id": key_id,
        "org_id": org_id,
        "created_at": created_at.isoformat(),
        "scopes": scopes or [],
    }
