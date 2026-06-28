from enum import Enum


class UserRole(str, Enum):
    DEVELOPER = "developer"
    TECH_LEAD = "tech_lead"
    RELEASE_MANAGER = "release_manager"
    ADMIN = "admin"


class ReleaseStatus(str, Enum):
    DRAFT = "draft"
    SUBMITTED = "submitted"
    TECH_LEAD_REVIEW = "tech_lead_review"
    TECH_LEAD_APPROVED = "tech_lead_approved"
    TECH_LEAD_REJECTED = "tech_lead_rejected"
    RELEASE_MANAGER_REVIEW = "release_manager_review"
    RELEASE_MANAGER_APPROVED = "release_manager_approved"
    RELEASE_MANAGER_REJECTED = "release_manager_rejected"
    SCHEDULED = "scheduled"
    DEPLOYING = "deploying"
    DEPLOYED = "deployed"
    DEPLOYMENT_FAILED = "deployment_failed"
    CANCELLED = "cancelled"


class ReleaseType(str, Enum):
    HOTFIX = "hotfix"
    PATCH = "patch"
    MINOR = "minor"
    MAJOR = "major"
    EMERGENCY = "emergency"


class Priority(str, Enum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"


class ApprovalAction(str, Enum):
    APPROVE = "approve"
    REJECT = "reject"
    REQUEST_CHANGES = "request_changes"


class Environment(str, Enum):
    DEV = "dev"
    QA = "qa"
    UAT = "uat"
    STAGING = "staging"
    PRODUCTION = "production"


class AuditAction(str, Enum):
    CREATED = "created"
    SUBMITTED = "submitted"
    APPROVED = "approved"
    REJECTED = "rejected"
    STATE_CHANGED = "state_changed"
    DEPLOYMENT_STARTED = "deployment_started"
    DEPLOYMENT_COMPLETED = "deployment_completed"
    DEPLOYMENT_FAILED = "deployment_failed"
    CANCELLED = "cancelled"
    COMMENTED = "commented"
    UPDATED = "updated"
