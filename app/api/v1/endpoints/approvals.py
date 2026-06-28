from typing import List
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.models.user import User
from app.schemas.approval import ApprovalCreate, ApprovalResponse
from app.services.approval_service import ApprovalService
from app.core.dependencies import get_tech_lead_or_above

router = APIRouter(prefix="/release-requests", tags=["Approvals"])


@router.post("/{rrs_id}/approvals", response_model=ApprovalResponse, status_code=201)
def submit_approval(
    rrs_id: int,
    payload: ApprovalCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_tech_lead_or_above),
):
    """
    Submit an approval decision (approve / reject / request_changes).
    Only Tech Leads and Release Managers can approve.
    """
    return ApprovalService.submit_approval(db, rrs_id, payload, current_user)


@router.get("/{rrs_id}/approvals", response_model=List[ApprovalResponse])
def get_approvals(
    rrs_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_tech_lead_or_above),
):
    """List all approval history for a release request."""
    return ApprovalService.get_approvals_for_rrs(db, rrs_id)
