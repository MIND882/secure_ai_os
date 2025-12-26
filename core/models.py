from pydantic import BaseModel
from typing import Dict, Optional, Any


class ExecutionRequest(BaseModel):
    # ---- Identity (filled by auth + context resolver) ----
    principal_type: Optional[str] = None   # "user" | "service"
    user_id: Optional[int] = None
    service_id: Optional[int] = None
    org_id: Optional[int] = None
    project_id: Optional[int] = None

    # ---- Request data (from client) ----
    agent_id: Optional[int] = None
    action_type: str
    resource: str
    payload: Optional[Dict[str, Any]] = None


class PolicyDecision(BaseModel):
    allowed: bool
    reason: str
    limitations: Optional[Dict] = None
