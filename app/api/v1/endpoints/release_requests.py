from typing import List, Optional
from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.models.user import User
from app.schemas.release_request import (
    ReleaseRequestCreate, ReleaseRequestUpdate,
    ReleaseRequestResponse, ReleaseRequestDetail,
    StateTransitionRequest,
)
from app.services.release_service import ReleaseService
from app.services.state_machine import ReleasStateMachine
from app.core.dependencies import get_current_user
from app.utils.enums import ReleaseStatus

router = APIRouter(prefix="/release-requests", tags=["Release Requests"])


@router.post("/", response_model=ReleaseRequestResponse, status_code=201)
def create_release_request(
    payload: ReleaseRequestCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Create a new Release Request (RRS). Any authenticated user."""
    return ReleaseService.create(db, payload, current_user)


@router.get("/", response_model=List[ReleaseRequestResponse])
def list_release_requests(
    skip: int = Query(0, ge=0),
    limit: int = Query(20, ge=1, le=100),
    status: Optional[ReleaseStatus] = Query(None),
    my_requests: bool = Query(False, description="Show only my requests"),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """List release requests with optional filters."""
    requester_id = current_user.id if my_requests else None
    return ReleaseService.get_all(db, skip=skip, limit=limit, status_filter=status, requester_id=requester_id)


@router.get("/{rrs_id}", response_model=ReleaseRequestDetail)
def get_release_request(
    rrs_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Get a single release request with allowed transitions for the current user."""
    rrs = ReleaseService.get_by_id(db, rrs_id)
    allowed = ReleasStateMachine.get_allowed_transitions(rrs.status, current_user.role)
    result = ReleaseRequestDetail.model_validate(rrs)
    result.allowed_transitions = [s.value for s in allowed]
    return result


@router.patch("/{rrs_id}", response_model=ReleaseRequestResponse)
def update_release_request(
    rrs_id: int,
    payload: ReleaseRequestUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Update a release request. Only allowed in DRAFT or REJECTED state."""
    return ReleaseService.update(db, rrs_id, payload, current_user)


@router.post("/{rrs_id}/transition", response_model=ReleaseRequestResponse)
def transition_state(
    rrs_id: int,
    payload: StateTransitionRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """
    Transition the state of a release request.
    The state machine enforces valid transitions and role-based permissions.
    """
    return ReleaseService.transition_state(db, rrs_id, payload, current_user)


@router.delete("/{rrs_id}", status_code=200)
def delete_release_request(
    rrs_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Soft-delete a DRAFT release request. Only the requester can delete."""
    return ReleaseService.delete(db, rrs_id, current_user)
