from typing import List, Optional
from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.models.user import User
from app.models.audit_log import AuditLog
from app.core.dependencies import get_current_user
from app.utils.enums import AuditAction
from pydantic import BaseModel
from datetime import datetime


class AuditLogResponse(BaseModel):
    id: int
    release_request_id: int
    performed_by: int
    action: AuditAction
    from_status: Optional[str] = None
    to_status: Optional[str] = None
    description: Optional[str] = None
    ip_address: Optional[str] = None
    created_at: datetime

    model_config = {"from_attributes": True}


router = APIRouter(prefix="/audit", tags=["Audit Logs"])


@router.get("/release-requests/{rrs_id}", response_model=List[AuditLogResponse])
def get_audit_trail(
    rrs_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Get full audit trail for a release request."""
    return (
        db.query(AuditLog)
        .filter(AuditLog.release_request_id == rrs_id)
        .order_by(AuditLog.created_at.asc())
        .all()
    )


@router.get("/", response_model=List[AuditLogResponse])
def get_all_audit_logs(
    skip: int = Query(0, ge=0),
    limit: int = Query(50, ge=1, le=200),
    action: Optional[AuditAction] = Query(None),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Get all audit logs across the platform with optional action filter."""
    query = db.query(AuditLog)
    if action:
        query = query.filter(AuditLog.action == action)
    return query.order_by(AuditLog.created_at.desc()).offset(skip).limit(limit).all()
