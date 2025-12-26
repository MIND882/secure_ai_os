from fastapi import APIRouter, Depends, HTTPException
from services.auth_resolver import resolve_auth
from services.approval_executor import ApprovalExecutor, ApprovalExecutionError

router = APIRouter()

@router.post("/approvals/{approval_id}/execute")
def execute_approved_action(
    approval_id: int,
    auth=Depends(resolve_auth),
):
    try:
        result = ApprovalExecutor.execute(
            approval_id=approval_id,
            principal=auth,
        )
        return {
            "decision": "ALLOWED",
            "execution": result,
        }
    except ApprovalExecutionError as exc:
        raise HTTPException(status_code=400, detail=str(exc))
