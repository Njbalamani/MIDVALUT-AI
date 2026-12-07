from sqlalchemy import Column, Integer, String, DateTime, ForeignKey, Text, Float
from sqlalchemy.orm import relationship
from datetime import datetime, timezone
from app.db.session import Base

class Encounter(Base):
    __tablename__ = "encounters"
    id = Column(Integer, primary_key=True)
    patient_id = Column(Integer, ForeignKey("patients.id"), nullable=False, index=True)
    practitioner_id = Column(Integer, ForeignKey("practitioners.id"), nullable=True)
    organization_id = Column(Integer, ForeignKey("organizations.id"), nullable=False, index=True)
    encounter_type = Column(String(100), default="consultation")
    status = Column(String(50), default="finished")
    reason = Column(String(255))
    start_time = Column(DateTime, default=lambda: datetime.utcnow())
    end_time = Column(DateTime, nullable=True)
    notes = Column(Text)
    fhir_id = Column(String(64), unique=True, index=True)
    patient = relationship("Patient", back_populates="encounters")

class MedicalRecord(Base):
    __tablename__ = "medical_records"
    id = Column(Integer, primary_key=True)
    patient_id = Column(Integer, ForeignKey("patients.id"), nullable=False, index=True)
    encounter_id = Column(Integer, ForeignKey("encounters.id"), nullable=True)
    organization_id = Column(Integer, ForeignKey("organizations.id"), nullable=False, index=True)
    record_type = Column(String(100), default="progress_note")
    title = Column(String(255), nullable=False)
    content = Column(Text)
    created_by = Column(Integer, ForeignKey("users.id"), nullable=True)
    created_at = Column(DateTime, default=lambda: datetime.utcnow())
    fhir_id = Column(String(64), unique=True, index=True)
    patient = relationship("Patient", back_populates="medical_records")

class Condition(Base):
    __tablename__ = "conditions"
    id = Column(Integer, primary_key=True)
    patient_id = Column(Integer, ForeignKey("patients.id"), nullable=False, index=True)
    code = Column(String(50))
    name = Column(String(255), nullable=False)
    clinical_status = Column(String(50), default="active")
    onset_date = Column(DateTime, nullable=True)
    notes = Column(Text)
    fhir_id = Column(String(64), unique=True, index=True)
    patient = relationship("Patient", back_populates="conditions")

class Allergy(Base):
    __tablename__ = "allergies"
    id = Column(Integer, primary_key=True)
    patient_id = Column(Integer, ForeignKey("patients.id"), nullable=False, index=True)
    substance = Column(String(200), nullable=False)
    reaction = Column(String(255))
    severity = Column(String(50))
    recorded_at = Column(DateTime, default=lambda: datetime.utcnow())
    patient = relationship("Patient", back_populates="allergies")

class Observation(Base):
    __tablename__ = "observations"
    id = Column(Integer, primary_key=True)
    patient_id = Column(Integer, ForeignKey("patients.id"), nullable=False, index=True)
    encounter_id = Column(Integer, ForeignKey("encounters.id"), nullable=True)
    code = Column(String(50))
    display = Column(String(255), nullable=False)
    value = Column(String(100))
    unit = Column(String(50))
    effective_at = Column(DateTime, default=lambda: datetime.utcnow())
    fhir_id = Column(String(64), unique=True, index=True)
    patient = relationship("Patient", back_populates="observations")

class Medication(Base):
    __tablename__ = "medications"
    id = Column(Integer, primary_key=True)
    patient_id = Column(Integer, ForeignKey("patients.id"), nullable=False, index=True)
    name = Column(String(200), nullable=False)
    dosage = Column(String(100))
    status = Column(String(50), default="active")
    prescribed_by = Column(String(200))
    start_date = Column(DateTime, nullable=True)
    end_date = Column(DateTime, nullable=True)
    fhir_id = Column(String(64), unique=True, index=True)
    patient = relationship("Patient", back_populates="medications")

class DiagnosticReport(Base):
    __tablename__ = "diagnostic_reports"
    id = Column(Integer, primary_key=True)
    patient_id = Column(Integer, ForeignKey("patients.id"), nullable=False, index=True)
    encounter_id = Column(Integer, ForeignKey("encounters.id"), nullable=True)
    code = Column(String(50))
    title = Column(String(255), nullable=False)
    conclusion = Column(Text)
    status = Column(String(50), default="final")
    issued_at = Column(DateTime, default=lambda: datetime.utcnow())
    fhir_id = Column(String(64), unique=True, index=True)
    patient = relationship("Patient", back_populates="diagnostic_reports")

