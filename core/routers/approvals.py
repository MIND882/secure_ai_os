from fastapi import APIRouter, Depends, HTTPException
from services.db import get_connection
from services.auth_resolver import resolve_auth

router = APIRouter(prefix="/approvals", tags=["approvals"])


def _get_pending_request(approval_id: int):
    conn = get_connection()
    cur = conn.cursor()

    cur.execute(
        """
        SELECT id, status
        FROM approval_requests
        WHERE id = %s
        """,
        (approval_id,),
    )

    row = cur.fetchone()
    cur.close()
    conn.close()

    if not row:
        raise HTTPException(status_code=404, detail="Approval request not found")

    if row[1] != "pending":
        raise HTTPException(
            status_code=400,
            detail="Approval request already decided",
        )

    return True


@router.post("/{approval_id}/approve")
def approve_request(
    approval_id: int,
    auth=Depends(resolve_auth),
):
    """
    Approve a pending approval request
    """
    if auth["principal_type"] != "user":
        raise HTTPException(status_code=403, detail="Only users can approve")

    _get_pending_request(approval_id)

    conn = get_connection()
    cur = conn.cursor()

    # Update request
    cur.execute(
        """
        UPDATE approval_requests
        SET status = 'approved',
            decided_at = NOW()
        WHERE id = %s
        """,
        (approval_id,),
    )

    # Insert decision record
    cur.execute(
        """
        INSERT INTO approval_decisions (
            approval_request_id,
            reviewer_user_id,
            decision
        )
        VALUES (%s, %s, 'approved')
        """,
        (approval_id, auth["user_id"]),
    )

    conn.commit()
    cur.close()
    conn.close()

    return {
        "approval_id": approval_id,
        "decision": "approved",
        "message": "Approval granted",
    }


@router.post("/{approval_id}/reject")
def reject_request(
    approval_id: int,
    auth=Depends(resolve_auth),
):
    """
    Reject a pending approval request
    """
    if auth["principal_type"] != "user":
        raise HTTPException(status_code=403, detail="Only users can reject")

    _get_pending_request(approval_id)

    conn = get_connection()
    cur = conn.cursor()

    cur.execute(
        """
        UPDATE approval_requests
        SET status = 'rejected',
            decided_at = NOW()
        WHERE id = %s
        """,
        (approval_id,),
    )

    cur.execute(
        """
        INSERT INTO approval_decisions (
            approval_request_id,
            reviewer_user_id,
            decision
        )
        VALUES (%s, %s, 'rejected')
        """,
        (approval_id, auth["user_id"]),
    )

    conn.commit()
    cur.close()
    conn.close()

    return {
        "approval_id": approval_id,
        "decision": "rejected",
        "message": "Approval rejected",
    }
