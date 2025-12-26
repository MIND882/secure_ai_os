from fastapi import APIRouter, Depends
import uuid

from models import ExecutionRequest
from services.auth_resolver import resolve_auth
from services.policy_engine import evaluate_policy
from services.sandbox_runner import run_in_sandbox
from services.audit_service import AuditService
from services.rate_limit_service import RateLimitService, RateLimitExceeded
from services.approval_service import ApprovalService
from core.services.context_resolver import resolve_context
from core.services.audit_service import AuditDecision
router = APIRouter()

POLICY_DENY = "POLICY_DENY"
RATE_LIMIT = "RATE_LIMIT_EXCEEDED"
SANDBOX_FAIL = "SANDBOX_FAIL"


@router.post("/execute")
def execute_action(
    request: ExecutionRequest,
    principal=Depends(resolve_auth),
):
    """
    SINGLE ENTRY POINT (ENTERPRISE SAFE)

    Flow:
    AUTH → CONTEXT → RATE LIMIT → POLICY
      → DENY
      → REQUIRE_APPROVAL
      → ALLOW → SANDBOX
    """

    # ------------------------------------------------------------------
    # 1️⃣ Identity + Context
    # ------------------------------------------------------------------
    context = resolve_context(principal)

    request.principal_type = principal["principal_type"]
    request.user_id = principal.get("user_id")
    request.service_id = principal.get("service_id")
    request.org_id = context["org_id"]
    request.project_id = context["project_id"]

    # ------------------------------------------------------------------
    # 2️⃣ Rate limit (org + project)
    # ------------------------------------------------------------------
    try:
        RateLimitService.check_and_increment(
            org_id=request.org_id,
            project_id=request.project_id,
        )
    except RateLimitExceeded as exc:
        AuditService.log(
            request=request,
            decision="DENIED",
            reason=str(exc),
        )
        return {
            "decision": "DENIED",
            "reason_code": RATE_LIMIT,
            "reason": str(exc),
        }

    # ------------------------------------------------------------------
    # 3️⃣ Policy evaluation (OPA)
    # ------------------------------------------------------------------
    policy_input = {
        "principal": {
            "type": request.principal_type,
            "user_id": request.user_id,
            "service_id": request.service_id,
        },
        "org": {"id": request.org_id},
        "project": {
            "id": request.project_id,
            "plan": context.get("plan"),
        },
        "action": {
            "type": request.action_type,
            "resource": request.resource,
        },
        "context": {},
    }

    decision, reason = evaluate_policy(policy_input)

    audit_decision = (
        AuditDecision.ALLOWED
        if decision == "allow"
        else AuditDecision.DENIED
    )

    AuditService.log(
        request=request,
        decision=audit_decision,
        reason=reason,
    )
    # ------------------------------------------------------------------
    # ❌ HARD DENY
    # ------------------------------------------------------------------
    if decision == "deny":
        return {
            "decision": "DENIED",
            "reason_code": POLICY_DENY,
            "reason": reason,
            "policy_engine": "opa",
        }

    # ------------------------------------------------------------------
    # ⏸️ REQUIRE APPROVAL
    # ------------------------------------------------------------------
    if decision == "require_approval":
        approval_id = ApprovalService.create_request(
            request=request,
            reason=reason,
        )
        return {
            "decision": "REQUIRE_APPROVAL",
            "approval_id": approval_id,
            "reason": reason,
            "message": "Waiting for human approval",
        }

    # ------------------------------------------------------------------
    # ✅ ALLOW → SANDBOX
    # ------------------------------------------------------------------
    execution_id = str(uuid.uuid4())

    try:
        sandbox_result = run_in_sandbox(
            action_type=request.action_type,
            payload=request.payload or {},
        )

        AuditService.log(
            request=request,
            decision=AuditDecision.ALLOWED,
            reason="Executed inside sandbox",
        )

        return {
            "decision": "ALLOWED",
            "execution_id": execution_id,
            "policy_engine": "opa",
            "sandbox": sandbox_result,
        }

    except Exception:
        AuditService.log(
            request=request,
            decision="DENIED",
            reason="Sandbox execution failed",
        )
        return {
            "decision": "DENIED",
            "reason_code": SANDBOX_FAIL,
            "reason": "Sandbox execution failed",
        }
