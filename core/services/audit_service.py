from core.services.db import get_connection


class AuditService:
    @staticmethod
    def _get(request, key):
        """
        Safe accessor.
        Supports both:
        - Pydantic / object-style requests
        - dict-style requests (approval execution)
        """
        if isinstance(request, dict):
            return request.get(key)
        return getattr(request, key, None)

    @staticmethod
    def log(request, decision: str, reason: str):
        conn = get_connection()
        cur = conn.cursor()

        cur.execute(
            """
            INSERT INTO audit_logs (
                principal_type,
                user_id,
                service_id,
                action_type,
                resource,
                decision,
                reason
            )
            VALUES (%s, %s, %s, %s, %s, %s, %s)
            """,
            (
                AuditService._get(request, "principal_type"),
                AuditService._get(request, "user_id"),
                AuditService._get(request, "service_id"),
                AuditService._get(request, "action_type"),
                AuditService._get(request, "resource"),
                decision,
                reason,
            ),
        )

        conn.commit()
        cur.close()
        conn.close()


class AuditDecision:
    ALLOWED = "ALLOWED"
    DENIED = "DENIED"
