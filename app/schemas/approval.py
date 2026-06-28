from pydantic import BaseModel
from typing import Optional
from datetime import datetime
from app.utils.enums import ApprovalAction, UserRole
from app.schemas.user import UserResponse


class ApprovalCreate(BaseModel):
    action: ApprovalAction
    comments: Optional[str] = None


class ApprovalResponse(BaseModel):
    id: int
    release_request_id: int
    approver_id: int
    approver_role: UserRole
    action: ApprovalAction
    comments: Optional[str] = None
    action_taken_at: datetime
    created_at: datetime
    approver: UserResponse

    model_config = {"from_attributes": True}
