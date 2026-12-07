from sqlalchemy import Column, Integer, String, DateTime, ForeignKey, Text, Boolean
from sqlalchemy.orm import relationship
from datetime import datetime, timezone
from app.db.session import Base

class PatientConsent(Base):
    __tablename__ = "patient_consents"
    id = Column(Integer, primary_key=True)
    patient_id = Column(Integer, ForeignKey("patients.id"), nullable=False, index=True)
    granted_to_org_id = Column(Integer, ForeignKey("organizations.id"), nullable=False)
    scope = Column(String(100), default="records_read")  # records_read, records_write, documents, exchange
    status = Column(String(50), default="active")  # active, revoked, expired
    purpose = Column(String(255))
    granted_at = Column(DateTime, default=lambda: datetime.utcnow())
    expires_at = Column(DateTime, nullable=True)
    revoked_at = Column(DateTime, nullable=True)
    created_by = Column(Integer, ForeignKey("users.id"), nullable=True)

    patient = relationship("Patient", back_populates="consents")
    granted_to_org = relationship("Organization")

class RecordExchangeRequest(Base):
    __tablename__ = "record_exchange_requests"
    id = Column(Integer, primary_key=True)
    patient_id = Column(Integer, ForeignKey("patients.id"), nullable=False, index=True)
    requesting_org_id = Column(Integer, ForeignKey("organizations.id"), nullable=False)
    target_org_id = Column(Integer, ForeignKey("organizations.id"), nullable=False)
    requested_by = Column(Integer, ForeignKey("users.id"), nullable=False)
    status = Column(String(50), default="pending")  # pending, approved, rejected, completed
    reason = Column(Text)
    response_notes = Column(Text)
    created_at = Column(DateTime, default=lambda: datetime.utcnow())
    resolved_at = Column(DateTime, nullable=True)

    patient = relationship("Patient")
    requesting_org = relationship("Organization", foreign_keys=[requesting_org_id])
    target_org = relationship("Organization", foreign_keys=[target_org_id])

