from services.db import get_connection


class ApprovalService:
    @staticmethod
    def create_request(*, request, reason: str) -> int:
        """
        Create approval request and return approval_id
        """
        conn = get_connection()
        cur = conn.cursor()

        cur.execute(
            """
            INSERT INTO approval_requests (
                principal_type,
                user_id,
                service_id,
                org_id,
                project_id,
                action_type,
                resource,
                policy_reason
            )
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
            RETURNING id
            """,
            (
                request.principal_type,
                request.user_id,
                request.service_id,
                request.org_id,
                request.project_id,
                request.action_type,
                request.resource,
                reason,
            ),
        )

        approval_id = cur.fetchone()[0]
        conn.commit()

        cur.close()
        conn.close()

        return approval_id
