"""Initial schema - users, release_requests, approvals, audit_logs

Revision ID: 001
Revises: 
Create Date: 2024-01-01 00:00:00.000000
"""
from typing import Sequence, Union
from alembic import op
import sqlalchemy as sa

revision: str = "001"
down_revision: Union[str, None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    # ── users ──────────────────────────────────────────────────────────────
    op.create_table(
        "users",
        sa.Column("id", sa.Integer(), primary_key=True, autoincrement=True),
        sa.Column("employee_id", sa.String(20), unique=True, nullable=False),
        sa.Column("full_name", sa.String(100), nullable=False),
        sa.Column("email", sa.String(150), unique=True, nullable=False),
        sa.Column("hashed_password", sa.String(255), nullable=False),
        sa.Column("role", sa.Enum("DEVELOPER", "TECH_LEAD", "RELEASE_MANAGER", "ADMIN", name="userrole"), nullable=False),
        sa.Column("department", sa.String(100), nullable=True),
        sa.Column("is_active", sa.Boolean(), default=True, nullable=False),
        sa.Column("last_login", sa.DateTime(), nullable=True),
        sa.Column("created_at", sa.DateTime(), nullable=False),
        sa.Column("updated_at", sa.DateTime(), nullable=False),
    )
    op.create_index("ix_users_email", "users", ["email"])
    op.create_index("ix_users_employee_id", "users", ["employee_id"])

    # ── release_requests ────────────────────────────────────────────────────
    op.create_table(
        "release_requests",
        sa.Column("id", sa.Integer(), primary_key=True, autoincrement=True),
        sa.Column("rrs_number", sa.String(30), unique=True, nullable=False),
        sa.Column("title", sa.String(200), nullable=False),
        sa.Column("description", sa.Text(), nullable=False),
        sa.Column("release_type", sa.Enum("hotfix","patch","minor","major","emergency", name="releasetype"), nullable=False),
        sa.Column("priority", sa.Enum("low","medium","high","critical", name="priority"), nullable=False),
        sa.Column("target_environment", sa.Enum("dev","qa","uat","staging","production", name="environment"), nullable=False),
        sa.Column("status", sa.Enum(
            "draft","submitted","tech_lead_review","tech_lead_approved","tech_lead_rejected",
            "release_manager_review","release_manager_approved","release_manager_rejected",
            "scheduled","deploying","deployed","deployment_failed","cancelled",
            name="releasestatus"
        ), nullable=False),
        sa.Column("requested_deploy_date", sa.DateTime(), nullable=True),
        sa.Column("scheduled_deploy_date", sa.DateTime(), nullable=True),
        sa.Column("actual_deploy_date", sa.DateTime(), nullable=True),
        sa.Column("repository_url", sa.String(300), nullable=True),
        sa.Column("branch_name", sa.String(100), nullable=True),
        sa.Column("build_version", sa.String(50), nullable=True),
        sa.Column("rollback_plan", sa.Text(), nullable=True),
        sa.Column("test_evidence", sa.Text(), nullable=True),
        sa.Column("deployment_notes", sa.Text(), nullable=True),
        sa.Column("requester_id", sa.Integer(), sa.ForeignKey("users.id"), nullable=False),
        sa.Column("assigned_tech_lead_id", sa.Integer(), sa.ForeignKey("users.id"), nullable=True),
        sa.Column("assigned_release_manager_id", sa.Integer(), sa.ForeignKey("users.id"), nullable=True),
        sa.Column("is_active", sa.Boolean(), default=True, nullable=False),
        sa.Column("created_at", sa.DateTime(), nullable=False),
        sa.Column("updated_at", sa.DateTime(), nullable=False),
    )
    op.create_index("ix_release_requests_rrs_number", "release_requests", ["rrs_number"])
    op.create_index("ix_release_requests_status", "release_requests", ["status"])

    # ── approvals ────────────────────────────────────────────────────────────
    op.create_table(
        "approvals",
        sa.Column("id", sa.Integer(), primary_key=True, autoincrement=True),
        sa.Column("release_request_id", sa.Integer(), sa.ForeignKey("release_requests.id"), nullable=False),
        sa.Column("approver_id", sa.Integer(), sa.ForeignKey("users.id"), nullable=False),
        sa.Column("approver_role", sa.Enum("developer","tech_lead","release_manager","admin", name="userrole_approvals"), nullable=False),
        sa.Column("action", sa.Enum("approve","reject","request_changes", name="approvalaction"), nullable=False),
        sa.Column("comments", sa.Text(), nullable=True),
        sa.Column("action_taken_at", sa.DateTime(), nullable=False),
        sa.Column("created_at", sa.DateTime(), nullable=False),
        sa.Column("updated_at", sa.DateTime(), nullable=False),
    )
    op.create_index("ix_approvals_release_request_id", "approvals", ["release_request_id"])

    # ── audit_logs ───────────────────────────────────────────────────────────
    op.create_table(
        "audit_logs",
        sa.Column("id", sa.Integer(), primary_key=True, autoincrement=True),
        sa.Column("release_request_id", sa.Integer(), sa.ForeignKey("release_requests.id"), nullable=False),
        sa.Column("performed_by", sa.Integer(), sa.ForeignKey("users.id"), nullable=False),
        sa.Column("action", sa.Enum(
            "created","submitted","approved","rejected","state_changed",
            "deployment_started","deployment_completed","deployment_failed",
            "cancelled","commented","updated",
            name="auditaction"
        ), nullable=False),
        sa.Column("from_status", sa.String(50), nullable=True),
        sa.Column("to_status", sa.String(50), nullable=True),
        sa.Column("description", sa.Text(), nullable=True),
        sa.Column("metadata", sa.JSON(), nullable=True),
        sa.Column("ip_address", sa.String(45), nullable=True),
        sa.Column("created_at", sa.DateTime(), nullable=False),
        sa.Column("updated_at", sa.DateTime(), nullable=False),
    )
    op.create_index("ix_audit_logs_release_request_id", "audit_logs", ["release_request_id"])


def downgrade() -> None:
    op.drop_table("audit_logs")
    op.drop_table("approvals")
    op.drop_table("release_requests")
    op.drop_table("users")
#Test