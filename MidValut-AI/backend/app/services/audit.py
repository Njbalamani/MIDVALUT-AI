from sqlalchemy.orm import Session
from app.models.audit import AuditLog, SecurityEvent
from typing import Optional

def log_audit(db: Session, *, user_id: Optional[int], organization_id: Optional[int], action: str,
              resource_type: str = None, resource_id: str = None, patient_id: int = None,
              ip: str = None, ua: str = None, details: str = None):
    entry = AuditLog(
        user_id=user_id, organization_id=organization_id, action=action,
        resource_type=resource_type, resource_id=str(resource_id) if resource_id is not None else None,
        patient_id=patient_id, ip_address=ip, user_agent=ua, details=details
    )
    db.add(entry)
    db.commit()

def log_security_event(db: Session, *, event_type: str, user_id: int = None, email: str = None, ip: str = None, details: str = None):
    db.add(SecurityEvent(event_type=event_type, user_id=user_id, email=email, ip_address=ip, details=details))
    db.commit()
