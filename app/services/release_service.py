from datetime import datetime, timezone
from typing import List, Optional
from sqlalchemy.orm import Session
from fastapi import HTTPException, status

from app.models.release_request import ReleaseRequest
from app.models.audit_log import AuditLog
from app.models.user import User
from app.schemas.release_request import ReleaseRequestCreate, ReleaseRequestUpdate, StateTransitionRequest
from app.services.state_machine import ReleasStateMachine
from app.utils.enums import ReleaseStatus, AuditAction
from app.utils.helpers import generate_rrs_number


class ReleaseService:

    @staticmethod
    def create(db: Session, payload: ReleaseRequestCreate, current_user: User) -> ReleaseRequest:
        rrs = ReleaseRequest(
            rrs_number=generate_rrs_number(db),
            title=payload.title,
            description=payload.description,
            release_type=payload.release_type,
            priority=payload.priority,
            target_environment=payload.target_environment,
            requested_deploy_date=payload.requested_deploy_date,
            repository_url=payload.repository_url,
            branch_name=payload.branch_name,
            build_version=payload.build_version,
            rollback_plan=payload.rollback_plan,
            test_evidence=payload.test_evidence,
            assigned_tech_lead_id=payload.assigned_tech_lead_id,
            requester_id=current_user.id,
            status=ReleaseStatus.DRAFT,
        )
        db.add(rrs)
        db.flush()

        audit = AuditLog(
            release_request_id=rrs.id,
            performed_by=current_user.id,
            action=AuditAction.CREATED,
            from_status=None,
            to_status=ReleaseStatus.DRAFT.value,
            description=f"Release request created by {current_user.full_name}",
        )
        db.add(audit)
        db.commit()
        db.refresh(rrs)
        return rrs

    @staticmethod
    def get_by_id(db: Session, rrs_id: int) -> ReleaseRequest:
        rrs = db.query(ReleaseRequest).filter(
            ReleaseRequest.id == rrs_id, ReleaseRequest.is_active == True
        ).first()
        if not rrs:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Release request not found")
        return rrs

    @staticmethod
    def get_all(
        db: Session,
        skip: int = 0,
        limit: int = 20,
        status_filter: Optional[ReleaseStatus] = None,
        requester_id: Optional[int] = None,
    ) -> List[ReleaseRequest]:
        query = db.query(ReleaseRequest).filter(ReleaseRequest.is_active == True)
        if status_filter:
            query = query.filter(ReleaseRequest.status == status_filter)
        if requester_id:
            query = query.filter(ReleaseRequest.requester_id == requester_id)
        return query.order_by(ReleaseRequest.created_at.desc()).offset(skip).limit(limit).all()

    @staticmethod
    def update(db: Session, rrs_id: int, payload: ReleaseRequestUpdate, current_user: User) -> ReleaseRequest:
        rrs = ReleaseService.get_by_id(db, rrs_id)
        if rrs.status not in {ReleaseStatus.DRAFT, ReleaseStatus.TECH_LEAD_REJECTED}:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Only DRAFT or REJECTED requests can be edited",
            )
        update_data = payload.model_dump(exclude_unset=True)
        for field, value in update_data.items():
            setattr(rrs, field, value)

        audit = AuditLog(
            release_request_id=rrs.id,
            performed_by=current_user.id,
            action=AuditAction.UPDATED,
            description=f"Release request updated by {current_user.full_name}",
        )
        db.add(audit)
        db.commit()
        db.refresh(rrs)
        return rrs

    @staticmethod
    def transition_state(
        db: Session,
        rrs_id: int,
        payload: StateTransitionRequest,
        current_user: User,
    ) -> ReleaseRequest:
        rrs = ReleaseService.get_by_id(db, rrs_id)
        from_status = rrs.status

        # State machine validates transition & role permission
        new_status = ReleasStateMachine.validate_and_transition(
            from_status, payload.to_status, current_user.role
        )

        rrs.status = new_status

        # Set deployment timestamps
        if new_status == ReleaseStatus.DEPLOYING:
            rrs.actual_deploy_date = datetime.now(timezone.utc)
        if new_status == ReleaseStatus.SCHEDULED and payload.to_status == ReleaseStatus.SCHEDULED:
            rrs.scheduled_deploy_date = rrs.requested_deploy_date

        audit = AuditLog(
            release_request_id=rrs.id,
            performed_by=current_user.id,
            action=AuditAction.STATE_CHANGED,
            from_status=from_status.value,
            to_status=new_status.value,
            description=payload.comments or f"Status changed by {current_user.full_name}",
        )
        db.add(audit)
        db.commit()
        db.refresh(rrs)
        return rrs

    @staticmethod
    def delete(db: Session, rrs_id: int, current_user: User) -> dict:
        rrs = ReleaseService.get_by_id(db, rrs_id)
        if rrs.status not in {ReleaseStatus.DRAFT}:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Only DRAFT requests can be deleted",
            )
        if rrs.requester_id != current_user.id:
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Only the requester can delete")
        rrs.is_active = False
        db.commit()
        return {"detail": "Release request deleted successfully"}
