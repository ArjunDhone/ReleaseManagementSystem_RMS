from sqlalchemy import Column, Integer, String, Text, ForeignKey, Enum as SAEnum, DateTime
from sqlalchemy.orm import relationship
from app.db.base import Base, TimestampMixin
from app.utils.enums import ApprovalAction, UserRole


class Approval(Base, TimestampMixin):
    __tablename__ = "approvals"

    id = Column(Integer, primary_key=True, index=True)
    release_request_id = Column(Integer, ForeignKey("release_requests.id"), nullable=False, index=True)
    approver_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    approver_role = Column(SAEnum(UserRole), nullable=False)
    action = Column(SAEnum(ApprovalAction), nullable=False)
    comments = Column(Text, nullable=True)
    action_taken_at = Column(DateTime, nullable=False)

    # Relationships
    release_request = relationship("ReleaseRequest", back_populates="approvals")
    approver = relationship("User", back_populates="approvals")

    def __repr__(self):
        return f"<Approval(rr_id={self.release_request_id}, action={self.action}, by={self.approver_id})>"
