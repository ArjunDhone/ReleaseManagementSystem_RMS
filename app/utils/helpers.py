from datetime import datetime, timezone
from sqlalchemy.orm import Session
from app.models.release_request import ReleaseRequest


def generate_rrs_number(db: Session) -> str:
    """Generate sequential RRS number like RRS-2024-0001"""
    year = datetime.now(timezone.utc).year
    prefix = f"RRS-{year}-"
    last = (
        db.query(ReleaseRequest)
        .filter(ReleaseRequest.rrs_number.like(f"{prefix}%"))
        .order_by(ReleaseRequest.id.desc())
        .first()
    )
    if last:
        seq = int(last.rrs_number.split("-")[-1]) + 1
    else:
        seq = 1
    return f"{prefix}{seq:04d}"
