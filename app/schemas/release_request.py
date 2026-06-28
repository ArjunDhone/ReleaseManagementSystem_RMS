from pydantic import BaseModel, field_validator
from typing import Optional, List
from datetime import datetime
from app.utils.enums import ReleaseStatus, ReleaseType, Priority, Environment
from app.schemas.user import UserResponse


class ReleaseRequestCreate(BaseModel):
    title: str
    description: str
    release_type: ReleaseType = ReleaseType.PATCH
    priority: Priority = Priority.MEDIUM
    target_environment: Environment = Environment.PRODUCTION
    requested_deploy_date: Optional[datetime] = None
    repository_url: Optional[str] = None
    branch_name: Optional[str] = None
    build_version: Optional[str] = None
    rollback_plan: Optional[str] = None
    test_evidence: Optional[str] = None
    assigned_tech_lead_id: Optional[int] = None


class ReleaseRequestUpdate(BaseModel):
    title: Optional[str] = None
    description: Optional[str] = None
    release_type: Optional[ReleaseType] = None
    priority: Optional[Priority] = None
    requested_deploy_date: Optional[datetime] = None
    repository_url: Optional[str] = None
    branch_name: Optional[str] = None
    build_version: Optional[str] = None
    rollback_plan: Optional[str] = None
    test_evidence: Optional[str] = None
    deployment_notes: Optional[str] = None
    assigned_tech_lead_id: Optional[int] = None
    assigned_release_manager_id: Optional[int] = None


class StateTransitionRequest(BaseModel):
    to_status: ReleaseStatus
    comments: Optional[str] = None


class ReleaseRequestResponse(BaseModel):
    id: int
    rrs_number: str
    title: str
    description: str
    release_type: ReleaseType
    priority: Priority
    target_environment: Environment
    status: ReleaseStatus
    requested_deploy_date: Optional[datetime] = None
    scheduled_deploy_date: Optional[datetime] = None
    actual_deploy_date: Optional[datetime] = None
    repository_url: Optional[str] = None
    branch_name: Optional[str] = None
    build_version: Optional[str] = None
    rollback_plan: Optional[str] = None
    test_evidence: Optional[str] = None
    deployment_notes: Optional[str] = None
    requester_id: int
    assigned_tech_lead_id: Optional[int] = None
    assigned_release_manager_id: Optional[int] = None
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}


class ReleaseRequestDetail(ReleaseRequestResponse):
    requester: UserResponse
    allowed_transitions: List[str] = []
