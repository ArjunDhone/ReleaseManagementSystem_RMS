import pytest
from fastapi import HTTPException
from app.services.state_machine import ReleasStateMachine
from app.utils.enums import ReleaseStatus, UserRole


def test_valid_transition_draft_to_submitted():
    result = ReleasStateMachine.validate_and_transition(
        ReleaseStatus.DRAFT, ReleaseStatus.SUBMITTED, UserRole.DEVELOPER
    )
    assert result == ReleaseStatus.SUBMITTED


def test_invalid_transition_raises_exception():
    with pytest.raises(HTTPException) as exc_info:
        ReleasStateMachine.validate_and_transition(
            ReleaseStatus.DRAFT, ReleaseStatus.DEPLOYED, UserRole.DEVELOPER
        )
    assert exc_info.value.status_code == 422


def test_wrong_role_raises_forbidden():
    with pytest.raises(HTTPException) as exc_info:
        ReleasStateMachine.validate_and_transition(
            ReleaseStatus.TECH_LEAD_REVIEW, ReleaseStatus.TECH_LEAD_APPROVED, UserRole.DEVELOPER
        )
    assert exc_info.value.status_code == 403


def test_tech_lead_can_approve():
    result = ReleasStateMachine.validate_and_transition(
        ReleaseStatus.TECH_LEAD_REVIEW, ReleaseStatus.TECH_LEAD_APPROVED, UserRole.TECH_LEAD
    )
    assert result == ReleaseStatus.TECH_LEAD_APPROVED


def test_release_manager_can_approve():
    result = ReleasStateMachine.validate_and_transition(
        ReleaseStatus.RELEASE_MANAGER_REVIEW, ReleaseStatus.RELEASE_MANAGER_APPROVED, UserRole.RELEASE_MANAGER
    )
    assert result == ReleaseStatus.RELEASE_MANAGER_APPROVED


def test_admin_can_do_any_transition():
    result = ReleasStateMachine.validate_and_transition(
        ReleaseStatus.TECH_LEAD_REVIEW, ReleaseStatus.TECH_LEAD_APPROVED, UserRole.ADMIN
    )
    assert result == ReleaseStatus.TECH_LEAD_APPROVED


def test_get_allowed_transitions_for_developer():
    allowed = ReleasStateMachine.get_allowed_transitions(ReleaseStatus.DRAFT, UserRole.DEVELOPER)
    assert ReleaseStatus.SUBMITTED in allowed


def test_terminal_state_has_no_transitions():
    allowed = ReleasStateMachine.get_allowed_transitions(ReleaseStatus.DEPLOYED, UserRole.ADMIN)
    assert allowed == []


def test_release_manager_can_cancel():
    result = ReleasStateMachine.validate_and_transition(
        ReleaseStatus.SUBMITTED, ReleaseStatus.CANCELLED, UserRole.RELEASE_MANAGER
    )
    assert result == ReleaseStatus.CANCELLED


def test_developer_cannot_cancel():
    with pytest.raises(HTTPException) as exc_info:
        ReleasStateMachine.validate_and_transition(
            ReleaseStatus.SUBMITTED, ReleaseStatus.CANCELLED, UserRole.DEVELOPER
        )
    assert exc_info.value.status_code == 403
