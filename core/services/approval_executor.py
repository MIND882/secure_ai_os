import uuid
from services.sandbox_runner import run_in_sandbox
from services.audit_service import AuditService
from services.db import get_connection
from core.services.audit_service import AuditDecision

class ApprovalExecutionError(Exception):
    pass


class ApprovalExecutor:

    @staticmethod
    def execute(approval_id: int, principal: dict):
        conn = get_connection()
        cur = conn.cursor()

        # 1️⃣ Load approval request (LOCK row)
        cur.execute("""
            SELECT id, status, action_type, resource, payload,
                   org_id, project_id
            FROM approval_requests
            WHERE id = %s
            FOR UPDATE
        """, (approval_id,))
        row = cur.fetchone()

        if not row:
            raise ApprovalExecutionError("Approval not found")

        (
            _id,
            status,
            action_type,
            resource,
            payload,
            org_id,
            project_id,
        ) = row

        if status != "approved":
            raise ApprovalExecutionError(
                f"Approval not executable (status={status})"
            )

        # 🔒 Cross-org protection
        if principal.get("org_id") != org_id:
            raise ApprovalExecutionError("Cross-org execution not allowed")

        # 2️⃣ Execute sandbox
        execution_id = str(uuid.uuid4())

        result = run_in_sandbox(
            action_type=action_type,
            payload=payload or {},
        )

        # 3️⃣ Mark approval as executed
        cur.execute("""
            UPDATE approval_requests
            SET status = 'approved',
                executed_at = NOW(),
                execution_id = %s
            WHERE id = %s
        """, (execution_id, approval_id))

        conn.commit()

        # 4️⃣ Audit
        AuditService.log(
            request={
                "principal_type": principal["principal_type"],
                "user_id": principal.get("user_id"),
                "service_id": principal.get("service_id"),
                "action_type": action_type,
                "resource": resource,
            },
            decision=AuditDecision.ALLOWED,
            reason="Executed after approval",
        )

        return {
            "execution_id": execution_id,
            "sandbox": result,
        }
