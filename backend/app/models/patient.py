from sqlalchemy import Column, Integer, String, Date, DateTime, ForeignKey, Text, Boolean
from sqlalchemy.orm import relationship
from datetime import datetime, timezone
from app.db.session import Base

class Patient(Base):
    __tablename__ = "patients"
    id = Column(Integer, primary_key=True)
    mrn = Column(String(50), unique=True, index=True, nullable=False)  # medical record number
    first_name = Column(String(100), nullable=False)
    last_name = Column(String(100), nullable=False)
    dob = Column(Date, nullable=False)
    gender = Column(String(20))
    phone = Column(String(50))
    email = Column(String(200))
    address = Column(String(255))
    emergency_contact_name = Column(String(200))
    emergency_contact_phone = Column(String(50))
    blood_type = Column(String(10))
    organization_id = Column(Integer, ForeignKey("organizations.id"), nullable=False, index=True)
    fhir_id = Column(String(64), unique=True, index=True)
    created_at = Column(DateTime, default=lambda: datetime.utcnow())

    organization = relationship("Organization", back_populates="patients")
    encounters = relationship("Encounter", back_populates="patient")
    medical_records = relationship("MedicalRecord", back_populates="patient")
    conditions = relationship("Condition", back_populates="patient")
    allergies = relationship("Allergy", back_populates="patient")
    observations = relationship("Observation", back_populates="patient")
    medications = relationship("Medication", back_populates="patient")
    diagnostic_reports = relationship("DiagnosticReport", back_populates="patient")
    documents = relationship("MedicalDocument", back_populates="patient")
    consents = relationship("PatientConsent", back_populates="patient")

class Practitioner(Base):
    __tablename__ = "practitioners"
    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=True)
    full_name = Column(String(200), nullable=False)
    specialty = Column(String(100))
    license_number = Column(String(100))
    organization_id = Column(Integer, ForeignKey("organizations.id"), nullable=False)
    fhir_id = Column(String(64), unique=True, index=True)
    organization = relationship("Organization", back_populates="practitioners")

