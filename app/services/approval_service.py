from datetime import datetime, timezone
from typing import List
from sqlalchemy.orm import Session
from fastapi import HTTPException, status

from app.models.approval import Approval
from app.models.audit_log import AuditLog
from app.models.user import User
from app.schemas.approval import ApprovalCreate
from app.services.release_service import ReleaseService
from app.services.state_machine import ReleasStateMachine
from app.utils.enums import (
    ApprovalAction, AuditAction, ReleaseStatus, UserRole
)

# Map: approver role -> expected review state -> outcome states
APPROVAL_FLOW = {
    UserRole.TECH_LEAD: {
        "review_state": ReleaseStatus.TECH_LEAD_REVIEW,
        "approve_state": ReleaseStatus.TECH_LEAD_APPROVED,
        "reject_state": ReleaseStatus.TECH_LEAD_REJECTED,
    },
    UserRole.RELEASE_MANAGER: {
        "review_state": ReleaseStatus.RELEASE_MANAGER_REVIEW,
        "approve_state": ReleaseStatus.RELEASE_MANAGER_APPROVED,
        "reject_state": ReleaseStatus.RELEASE_MANAGER_REJECTED,
    },
}


class ApprovalService:

    @staticmethod
    def submit_approval(
        db: Session,
        rrs_id: int,
        payload: ApprovalCreate,
        current_user: User,
    ) -> Approval:
        rrs = ReleaseService.get_by_id(db, rrs_id)

        flow = APPROVAL_FLOW.get(current_user.role)
        if not flow:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Your role is not part of the approval chain",
            )

        if rrs.status != flow["review_state"]:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=(
                    f"Request must be in '{flow['review_state'].value}' state for your approval. "
                    f"Current state: '{rrs.status.value}'"
                ),
            )

        # Determine new status
        if payload.action == ApprovalAction.APPROVE:
            new_status = flow["approve_state"]
        elif payload.action == ApprovalAction.REJECT:
            new_status = flow["reject_state"]
        else:
            # REQUEST_CHANGES — stays in same review state but logs the action
            new_status = rrs.status

        # Validate via state machine
        if new_status != rrs.status:
            ReleasStateMachine.validate_and_transition(rrs.status, new_status, current_user.role)

        approval = Approval(
            release_request_id=rrs.id,
            approver_id=current_user.id,
            approver_role=current_user.role,
            action=payload.action,
            comments=payload.comments,
            action_taken_at=datetime.now(timezone.utc),
        )
        db.add(approval)

        rrs.status = new_status

        audit_action = AuditAction.APPROVED if payload.action == ApprovalAction.APPROVE else AuditAction.REJECTED
        audit = AuditLog(
            release_request_id=rrs.id,
            performed_by=current_user.id,
            action=audit_action,
            from_status=flow["review_state"].value,
            to_status=new_status.value,
            description=payload.comments or f"{payload.action.value} by {current_user.full_name}",
        )
        db.add(audit)
        db.commit()
        db.refresh(approval)
        return approval

    @staticmethod
    def get_approvals_for_rrs(db: Session, rrs_id: int) -> List[Approval]:
        ReleaseService.get_by_id(db, rrs_id)
        return (
            db.query(Approval)
            .filter(Approval.release_request_id == rrs_id)
            .order_by(Approval.created_at.asc())
            .all()
        )
