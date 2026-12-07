from sqlalchemy import Column, Integer, String, DateTime, ForeignKey, Text
from datetime import datetime, timezone
from app.db.session import Base

class AuditLog(Base):
    __tablename__ = "audit_logs"
    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=True)
    organization_id = Column(Integer, ForeignKey("organizations.id"), nullable=True)
    action = Column(String(100), nullable=False)  # e.g. patient.view, document.download
    resource_type = Column(String(100))
    resource_id = Column(String(100))
    patient_id = Column(Integer, ForeignKey("patients.id"), nullable=True)
    ip_address = Column(String(100))
    user_agent = Column(String(500))
    details = Column(Text)
    timestamp = Column(DateTime, default=lambda: datetime.utcnow(), index=True)

class SecurityEvent(Base):
    __tablename__ = "security_events"
    id = Column(Integer, primary_key=True)
    event_type = Column(String(100), nullable=False)  # login_success, login_failure, lockout, etc.
    user_id = Column(Integer, ForeignKey("users.id"), nullable=True)
    email = Column(String(200))
    ip_address = Column(String(100))
    details = Column(Text)
    timestamp = Column(DateTime, default=lambda: datetime.utcnow(), index=True)

class FHIRResource(Base):
    __tablename__ = "fhir_resources"
    id = Column(Integer, primary_key=True)
    resource_type = Column(String(50), nullable=False, index=True)
    fhir_id = Column(String(64), nullable=False, index=True)
    internal_id = Column(Integer, nullable=True)
    patient_id = Column(Integer, ForeignKey("patients.id"), nullable=True)
    version = Column(Integer, default=1)
    resource_json = Column(Text, nullable=False)
    source = Column(String(50), default="internal")  # internal, imported
    created_at = Column(DateTime, default=lambda: datetime.utcnow())
    updated_at = Column(DateTime, default=lambda: datetime.utcnow())

