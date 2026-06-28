from sqlalchemy import Column, Integer, String, Text, ForeignKey, Enum as SAEnum, JSON
from sqlalchemy.orm import relationship
from app.db.base import Base, TimestampMixin
from app.utils.enums import AuditAction


class AuditLog(Base, TimestampMixin):
    __tablename__ = "audit_logs"

    id = Column(Integer, primary_key=True, index=True)
    release_request_id = Column(Integer, ForeignKey("release_requests.id"), nullable=False, index=True)
    performed_by = Column(Integer, ForeignKey("users.id"), nullable=False)
    action = Column(SAEnum(AuditAction), nullable=False)
    from_status = Column(String(50), nullable=True)
    to_status = Column(String(50), nullable=True)
    description = Column(Text, nullable=True)
    extra_metadata = Column(JSON, nullable=True)  # extra context as JSON blob
    ip_address = Column(String(45), nullable=True)

    # Relationships
    release_request = relationship("ReleaseRequest", back_populates="audit_logs")
    performed_by_user = relationship("User", back_populates="audit_logs")

    def __repr__(self):
        return f"<AuditLog(rr_id={self.release_request_id}, action={self.action})>"
