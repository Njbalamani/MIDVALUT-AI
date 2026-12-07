from sqlalchemy import Column, Integer, String, DateTime, ForeignKey, Text, Boolean
from sqlalchemy.orm import relationship
from datetime import datetime, timezone
from app.db.session import Base

class MedicalDocument(Base):
    __tablename__ = "medical_documents"
    id = Column(Integer, primary_key=True)
    patient_id = Column(Integer, ForeignKey("patients.id"), nullable=False, index=True)
    organization_id = Column(Integer, ForeignKey("organizations.id"), nullable=False, index=True)
    uploaded_by = Column(Integer, ForeignKey("users.id"), nullable=True)
    filename = Column(String(255), nullable=False)
    original_filename = Column(String(255), nullable=False)
    content_type = Column(String(100))
    file_path = Column(String(500), nullable=False)
    file_size = Column(Integer)
    doc_type = Column(String(100), default="unclassified")
    status = Column(String(50), default="uploaded")  # uploaded, processing, processed, failed
    created_at = Column(DateTime, default=lambda: datetime.utcnow())
    fhir_id = Column(String(64), unique=True, index=True)

    patient = relationship("Patient", back_populates="documents")
    processing_job = relationship("DocumentProcessingJob", back_populates="document", uselist=False)

class DocumentProcessingJob(Base):
    __tablename__ = "document_processing_jobs"
    id = Column(Integer, primary_key=True)
    document_id = Column(Integer, ForeignKey("medical_documents.id"), nullable=False, unique=True)
    status = Column(String(50), default="pending")  # pending, running, completed, failed
    ocr_text = Column(Text)
    summary = Column(Text)
    extracted_entities = Column(Text)  # JSON string
    classification = Column(String(100))
    confidence = Column(String(20))
    error_message = Column(Text)
    created_at = Column(DateTime, default=lambda: datetime.utcnow())
    completed_at = Column(DateTime, nullable=True)

    document = relationship("MedicalDocument", back_populates="processing_job")

