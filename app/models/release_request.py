from sqlalchemy import Column, Integer, String, Text, ForeignKey, Enum as SAEnum, DateTime, Boolean
from sqlalchemy.orm import relationship
from app.db.base import Base, TimestampMixin
from app.utils.enums import ReleaseStatus, ReleaseType, Priority, Environment


class ReleaseRequest(Base, TimestampMixin):
    __tablename__ = "release_requests"

    id = Column(Integer, primary_key=True, index=True)
    rrs_number = Column(String(30), unique=True, nullable=False, index=True)   # e.g. RRS-2024-0001
    title = Column(String(200), nullable=False)
    description = Column(Text, nullable=False)

    # Type, Priority, Environment
    release_type = Column(SAEnum(ReleaseType), nullable=False, default=ReleaseType.PATCH)
    priority = Column(SAEnum(Priority), nullable=False, default=Priority.MEDIUM)
    target_environment = Column(SAEnum(Environment), nullable=False, default=Environment.PRODUCTION)

    # State Machine Status
    status = Column(SAEnum(ReleaseStatus), nullable=False, default=ReleaseStatus.DRAFT, index=True)

    # Scheduling
    requested_deploy_date = Column(DateTime, nullable=True)
    actual_deploy_date = Column(DateTime, nullable=True)
    scheduled_deploy_date = Column(DateTime, nullable=True)

    # Technical Details
    repository_url = Column(String(300), nullable=True)
    branch_name = Column(String(100), nullable=True)
    build_version = Column(String(50), nullable=True)
    rollback_plan = Column(Text, nullable=True)
    test_evidence = Column(Text, nullable=True)
    deployment_notes = Column(Text, nullable=True)

    # Ownership
    requester_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    assigned_tech_lead_id = Column(Integer, ForeignKey("users.id"), nullable=True)
    assigned_release_manager_id = Column(Integer, ForeignKey("users.id"), nullable=True)

    is_active = Column(Boolean, default=True, nullable=False)

    # Relationships
    requester = relationship("User", back_populates="release_requests", foreign_keys=[requester_id])
    assigned_tech_lead = relationship("User", foreign_keys=[assigned_tech_lead_id])
    assigned_release_manager = relationship("User", foreign_keys=[assigned_release_manager_id])
    approvals = relationship("Approval", back_populates="release_request", cascade="all, delete-orphan")
    audit_logs = relationship("AuditLog", back_populates="release_request", cascade="all, delete-orphan")

    def __repr__(self):
        return f"<ReleaseRequest(rrs={self.rrs_number}, status={self.status})>"
