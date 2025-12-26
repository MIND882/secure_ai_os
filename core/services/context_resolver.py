from fastapi import HTTPException

from core.services.db import get_connection


def resolve_context(principal: dict) -> dict:
    """
    Attach org_id and project_id based on identity.

    principal = {
        "principal_type": "user" | "service",
        "user_id": int | None,
        "service_id": int | None
    }
    """

    conn = get_connection()
    cur = conn.cursor()

    try:
        # 🔑 SERVICE → API KEY
        if principal["principal_type"] == "service":
            cur.execute(
                """
                SELECT org_id, project_id
                FROM api_keys
                WHERE id = %s
                  AND is_active = TRUE
                """,
                (principal["service_id"],),
            )
            row = cur.fetchone()

            if not row:
                raise HTTPException(
                    status_code=403,
                    detail="Invalid or revoked API key",
                )

            org_id, project_id = row

        # 👤 USER → (temporary default project)
        elif principal["principal_type"] == "user":
            # ⚠️ TEMPORARY: single-org, single-project assumption
            # Later: user_orgs + project_memberships
            cur.execute(
                """
                SELECT id
                FROM organizations
                WHERE is_active = TRUE
                ORDER BY id
                LIMIT 1
                """
            )
            org = cur.fetchone()
            if not org:
                raise HTTPException(500, "No active organization")

            org_id = org[0]

            cur.execute(
                """
                SELECT id
                FROM projects
                WHERE org_id = %s
                  AND is_active = TRUE
                ORDER BY id
                LIMIT 1
                """,
                (org_id,),
            )
            project = cur.fetchone()
            if not project:
                raise HTTPException(500, "No active project")

            project_id = project[0]

        else:
            raise HTTPException(403, "Unknown principal type")

        return {
            "org_id": org_id,
            "project_id": project_id,
        }

    finally:
        cur.close()
        conn.close()
