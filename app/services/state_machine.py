"""
Release Request State Machine
------------------------------
Defines valid state transitions for the full lifecycle of an RRS Request.

Lifecycle:
  DRAFT -> SUBMITTED
  SUBMITTED -> TECH_LEAD_REVIEW
  TECH_LEAD_REVIEW -> TECH_LEAD_APPROVED | TECH_LEAD_REJECTED
  TECH_LEAD_APPROVED -> RELEASE_MANAGER_REVIEW
  TECH_LEAD_REJECTED -> DRAFT  (rework allowed)
  RELEASE_MANAGER_REVIEW -> RELEASE_MANAGER_APPROVED | RELEASE_MANAGER_REJECTED
  RELEASE_MANAGER_REJECTED -> TECH_LEAD_REVIEW  (sent back)
  RELEASE_MANAGER_APPROVED -> SCHEDULED
  SCHEDULED -> DEPLOYING
  DEPLOYING -> DEPLOYED | DEPLOYMENT_FAILED
  Any non-terminal state -> CANCELLED  (Release Manager or Admin only)
"""

from typing import Dict, Set, Optional
from fastapi import HTTPException, status
from app.utils.enums import ReleaseStatus, UserRole


# Adjacency map: current_status -> set of allowed next statuses
TRANSITIONS: Dict[ReleaseStatus, Set[ReleaseStatus]] = {
    ReleaseStatus.DRAFT: {ReleaseStatus.SUBMITTED, ReleaseStatus.CANCELLED},
    ReleaseStatus.SUBMITTED: {ReleaseStatus.TECH_LEAD_REVIEW, ReleaseStatus.CANCELLED},
    ReleaseStatus.TECH_LEAD_REVIEW: {
        ReleaseStatus.TECH_LEAD_APPROVED,
        ReleaseStatus.TECH_LEAD_REJECTED,
        ReleaseStatus.CANCELLED,
    },
    ReleaseStatus.TECH_LEAD_APPROVED: {ReleaseStatus.RELEASE_MANAGER_REVIEW, ReleaseStatus.CANCELLED},
    ReleaseStatus.TECH_LEAD_REJECTED: {ReleaseStatus.DRAFT, ReleaseStatus.CANCELLED},
    ReleaseStatus.RELEASE_MANAGER_REVIEW: {
        ReleaseStatus.RELEASE_MANAGER_APPROVED,
        ReleaseStatus.RELEASE_MANAGER_REJECTED,
        ReleaseStatus.CANCELLED,
    },
    ReleaseStatus.RELEASE_MANAGER_REJECTED: {ReleaseStatus.TECH_LEAD_REVIEW, ReleaseStatus.CANCELLED},
    ReleaseStatus.RELEASE_MANAGER_APPROVED: {ReleaseStatus.SCHEDULED, ReleaseStatus.CANCELLED},
    ReleaseStatus.SCHEDULED: {ReleaseStatus.DEPLOYING, ReleaseStatus.CANCELLED},
    ReleaseStatus.DEPLOYING: {ReleaseStatus.DEPLOYED, ReleaseStatus.DEPLOYMENT_FAILED},
    # Terminal states — no outward transitions
    ReleaseStatus.DEPLOYED: set(),
    ReleaseStatus.DEPLOYMENT_FAILED: {ReleaseStatus.SCHEDULED},  # allow re-schedule
    ReleaseStatus.CANCELLED: set(),
}

# Which roles may trigger each transition
ROLE_PERMISSIONS: Dict[tuple, Set[UserRole]] = {
    # (from_status, to_status) -> allowed roles
    (ReleaseStatus.DRAFT, ReleaseStatus.SUBMITTED): {UserRole.DEVELOPER, UserRole.TECH_LEAD, UserRole.ADMIN},
    (ReleaseStatus.SUBMITTED, ReleaseStatus.TECH_LEAD_REVIEW): {UserRole.TECH_LEAD, UserRole.ADMIN},
    (ReleaseStatus.TECH_LEAD_REVIEW, ReleaseStatus.TECH_LEAD_APPROVED): {UserRole.TECH_LEAD, UserRole.ADMIN},
    (ReleaseStatus.TECH_LEAD_REVIEW, ReleaseStatus.TECH_LEAD_REJECTED): {UserRole.TECH_LEAD, UserRole.ADMIN},
    (ReleaseStatus.TECH_LEAD_APPROVED, ReleaseStatus.RELEASE_MANAGER_REVIEW): {UserRole.RELEASE_MANAGER, UserRole.ADMIN},
    (ReleaseStatus.TECH_LEAD_REJECTED, ReleaseStatus.DRAFT): {UserRole.DEVELOPER, UserRole.TECH_LEAD, UserRole.ADMIN},
    (ReleaseStatus.RELEASE_MANAGER_REVIEW, ReleaseStatus.RELEASE_MANAGER_APPROVED): {UserRole.RELEASE_MANAGER, UserRole.ADMIN},
    (ReleaseStatus.RELEASE_MANAGER_REVIEW, ReleaseStatus.RELEASE_MANAGER_REJECTED): {UserRole.RELEASE_MANAGER, UserRole.ADMIN},
    (ReleaseStatus.RELEASE_MANAGER_REJECTED, ReleaseStatus.TECH_LEAD_REVIEW): {UserRole.TECH_LEAD, UserRole.ADMIN},
    (ReleaseStatus.RELEASE_MANAGER_APPROVED, ReleaseStatus.SCHEDULED): {UserRole.RELEASE_MANAGER, UserRole.ADMIN},
    (ReleaseStatus.SCHEDULED, ReleaseStatus.DEPLOYING): {UserRole.RELEASE_MANAGER, UserRole.ADMIN},
    (ReleaseStatus.DEPLOYING, ReleaseStatus.DEPLOYED): {UserRole.RELEASE_MANAGER, UserRole.ADMIN},
    (ReleaseStatus.DEPLOYING, ReleaseStatus.DEPLOYMENT_FAILED): {UserRole.RELEASE_MANAGER, UserRole.ADMIN},
    (ReleaseStatus.DEPLOYMENT_FAILED, ReleaseStatus.SCHEDULED): {UserRole.RELEASE_MANAGER, UserRole.ADMIN},
}

# Roles allowed to cancel any non-terminal release
CANCEL_ROLES = {UserRole.RELEASE_MANAGER, UserRole.ADMIN}
TERMINAL_STATES = {ReleaseStatus.DEPLOYED, ReleaseStatus.CANCELLED}


class ReleasStateMachine:

    @staticmethod
    def is_transition_valid(from_status: ReleaseStatus, to_status: ReleaseStatus) -> bool:
        return to_status in TRANSITIONS.get(from_status, set())

    @staticmethod
    def can_user_transition(
        from_status: ReleaseStatus,
        to_status: ReleaseStatus,
        user_role: UserRole,
    ) -> bool:
        if to_status == ReleaseStatus.CANCELLED:
            return user_role in CANCEL_ROLES and from_status not in TERMINAL_STATES
        key = (from_status, to_status)
        allowed_roles = ROLE_PERMISSIONS.get(key, set())
        return user_role in allowed_roles

    @staticmethod
    def validate_and_transition(
        from_status: ReleaseStatus,
        to_status: ReleaseStatus,
        user_role: UserRole,
    ) -> ReleaseStatus:
        """Validates transition + role permission, raises HTTPException on violation."""
        if not ReleasStateMachine.is_transition_valid(from_status, to_status):
            raise HTTPException(
                status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                detail=(
                    f"Invalid state transition: '{from_status.value}' → '{to_status.value}'. "
                    f"Allowed next states: {[s.value for s in TRANSITIONS.get(from_status, [])]}"
                ),
            )
        if not ReleasStateMachine.can_user_transition(from_status, to_status, user_role):
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail=f"Role '{user_role.value}' is not permitted to make this transition.",
            )
        return to_status

    @staticmethod
    def get_allowed_transitions(from_status: ReleaseStatus, user_role: UserRole) -> list:
        """Returns list of valid next states for this user's role."""
        allowed = []
        for to_status in TRANSITIONS.get(from_status, set()):
            if ReleasStateMachine.can_user_transition(from_status, to_status, user_role):
                allowed.append(to_status)
        return allowed
