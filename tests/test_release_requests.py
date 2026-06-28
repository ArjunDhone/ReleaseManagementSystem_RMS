import pytest
from fastapi.testclient import TestClient
from unittest.mock import MagicMock, patch
from main import app
from app.utils.enums import ReleaseStatus, ReleaseType, Priority, Environment, UserRole

client = TestClient(app)


def make_rrs():
    rrs = MagicMock()
    rrs.id = 1
    rrs.rrs_number = "RRS-2024-0001"
    rrs.title = "Payment Gateway Update"
    rrs.description = "Critical update to payment processing module"
    rrs.release_type = ReleaseType.PATCH
    rrs.priority = Priority.HIGH
    rrs.target_environment = Environment.PRODUCTION
    rrs.status = ReleaseStatus.DRAFT
    rrs.requester_id = 1
    rrs.assigned_tech_lead_id = None
    rrs.assigned_release_manager_id = None
    rrs.requested_deploy_date = None
    rrs.scheduled_deploy_date = None
    rrs.actual_deploy_date = None
    rrs.repository_url = "https://github.com/bank/payment-service"
    rrs.branch_name = "feature/payment-update"
    rrs.build_version = "1.2.3"
    rrs.rollback_plan = "Revert to v1.2.2"
    rrs.test_evidence = "UAT passed on 2024-01-01"
    rrs.deployment_notes = None
    rrs.is_active = True
    from datetime import datetime, timezone
    rrs.created_at = datetime.now(timezone.utc)
    rrs.updated_at = datetime.now(timezone.utc)
    return rrs


def test_create_release_request_requires_auth():
    response = client.post("/api/v1/release-requests/", json={
        "title": "Test Release",
        "description": "Test description",
    })
    assert response.status_code == 403


def test_state_machine_invalid_skip():
    """Ensure you cannot skip from DRAFT directly to DEPLOYED"""
    from app.services.state_machine import ReleasStateMachine
    from fastapi import HTTPException
    with pytest.raises(HTTPException) as exc:
        ReleasStateMachine.validate_and_transition(
            ReleaseStatus.DRAFT, ReleaseStatus.DEPLOYED, UserRole.ADMIN
        )
    assert exc.value.status_code == 422
    assert "Invalid state transition" in exc.value.detail


def test_full_happy_path_transitions():
    """Walk through the entire approval chain"""
    from app.services.state_machine import ReleasStateMachine
    chain = [
        (ReleaseStatus.DRAFT, ReleaseStatus.SUBMITTED, UserRole.DEVELOPER),
        (ReleaseStatus.SUBMITTED, ReleaseStatus.TECH_LEAD_REVIEW, UserRole.TECH_LEAD),
        (ReleaseStatus.TECH_LEAD_REVIEW, ReleaseStatus.TECH_LEAD_APPROVED, UserRole.TECH_LEAD),
        (ReleaseStatus.TECH_LEAD_APPROVED, ReleaseStatus.RELEASE_MANAGER_REVIEW, UserRole.RELEASE_MANAGER),
        (ReleaseStatus.RELEASE_MANAGER_REVIEW, ReleaseStatus.RELEASE_MANAGER_APPROVED, UserRole.RELEASE_MANAGER),
        (ReleaseStatus.RELEASE_MANAGER_APPROVED, ReleaseStatus.SCHEDULED, UserRole.RELEASE_MANAGER),
        (ReleaseStatus.SCHEDULED, ReleaseStatus.DEPLOYING, UserRole.RELEASE_MANAGER),
        (ReleaseStatus.DEPLOYING, ReleaseStatus.DEPLOYED, UserRole.RELEASE_MANAGER),
    ]
    for from_s, to_s, role in chain:
        result = ReleasStateMachine.validate_and_transition(from_s, to_s, role)
        assert result == to_s
