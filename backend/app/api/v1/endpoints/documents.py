from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, Form, Request
from fastapi.responses import FileResponse
from sqlalchemy.orm import Session
from typing import List
import os, uuid, shutil
from datetime import datetime, timezone

from app.db.session import get_db
from app.core.config import settings
from app.core.security import get_current_user, require_roles
from app.models.document import MedicalDocument, DocumentProcessingJob
from app.models.patient import Patient
from app.models.user import User
from app.services.audit import log_audit
from app.services.document_ai import process_document

router = APIRouter()

ALLOWED_TYPES = {"application/pdf", "image/png", "image/jpeg", "image/tiff", "text/plain"}
ALLOWED_EXT = {".pdf", ".png", ".jpg", ".jpeg", ".tif", ".tiff", ".txt"}

def _check_access(db: Session, current: User, patient: Patient):
    if current.role.name == "Super Admin": return
    if patient.organization_id != current.organization_id:
        # consent check
        from app.models.consent import PatientConsent
        consent = db.query(PatientConsent).filter(PatientConsent.patient_id==patient.id, PatientConsent.granted_to_org_id==current.organization_id, PatientConsent.status=="active").first()
        if not consent:
            raise HTTPException(status_code=403, detail="Access denied")

@router.post("/documents/upload")
def upload_document(request: Request, patient_id: int = Form(...), file: UploadFile = File(...),
                    db: Session = Depends(get_db), current=Depends(require_roles("Super Admin","Hospital Admin","Doctor","Nurse","Medical Records Officer"))):
    patient = db.query(Patient).filter(Patient.id == patient_id).first()
    if not patient: raise HTTPException(status_code=404, detail="Patient not found")
    _check_access(db, current, patient)
    ext = os.path.splitext(file.filename or "")[1].lower()
    if ext not in ALLOWED_EXT:
        raise HTTPException(status_code=400, detail="Unsupported file type")
    content = file.file.read()
    max_bytes = settings.MAX_UPLOAD_MB * 1024 * 1024
    if len(content) > max_bytes:
        raise HTTPException(status_code=400, detail="File too large")
    safe_name = f"{uuid.uuid4().hex}{ext}"
    dest_dir = os.path.join(settings.UPLOAD_DIR, str(patient.organization_id), str(patient.id))
    os.makedirs(dest_dir, exist_ok=True)
    dest_path = os.path.join(dest_dir, safe_name)
    with open(dest_path, "wb") as f:
        f.write(content)
    doc = MedicalDocument(
        patient_id=patient.id, organization_id=patient.organization_id, uploaded_by=current.id,
        filename=safe_name, original_filename=file.filename or safe_name,
        content_type=file.content_type or "application/octet-stream",
        file_path=dest_path, file_size=len(content), status="uploaded",
        fhir_id=f"docref-{uuid.uuid4().hex[:10]}"
    )
    db.add(doc); db.commit(); db.refresh(doc)
    # process synchronously for dev (Celery-ready abstraction: can be queued)
    process_document(db, doc)
    db.refresh(doc)
    log_audit(db, user_id=current.id, organization_id=current.organization_id, action="document.upload", resource_type="medical_document", resource_id=doc.id, patient_id=patient.id, ip=request.client.host if request.client else None)
    # notify org users (simple in-app notification)
    from app.models.notification import Notification
    db.add(Notification(organization_id=patient.organization_id, title="Document processed", message=f"Document '{doc.original_filename}' for patient {patient.mrn} was {doc.status}.", type="document", link=f"/documents"))
    db.commit()
    return {"id": doc.id, "status": doc.status, "doc_type": doc.doc_type, "original_filename": doc.original_filename}

@router.get("/patients/{patient_id}/documents")
def list_documents(patient_id: int, db: Session = Depends(get_db), current: User = Depends(get_current_user)):
    patient = db.query(Patient).filter(Patient.id == patient_id).first()
    if not patient: raise HTTPException(status_code=404, detail="Patient not found")
    _check_access(db, current, patient)
    docs = db.query(MedicalDocument).filter(MedicalDocument.patient_id == patient_id).order_by(MedicalDocument.created_at.desc()).all()
    out = []
    for d in docs:
        job = d.processing_job
        out.append({
            "id": d.id, "original_filename": d.original_filename, "content_type": d.content_type,
            "file_size": d.file_size, "doc_type": d.doc_type, "status": d.status, "created_at": d.created_at,
            "summary": job.summary if job else None,
            "classification": job.classification if job else None,
            "confidence": job.confidence if job else None,
            "extracted_entities": job.extracted_entities if job else None,
            "ocr_text_preview": (job.ocr_text[:500] if job and job.ocr_text else None),
            "processing_status": job.status if job else None,
            "source_document_id": d.id
        })
    log_audit(db, user_id=current.id, organization_id=current.organization_id, action="document.list", resource_type="medical_document", resource_id=patient_id, patient_id=patient_id)
    return out

@router.get("/documents/{doc_id}")
def get_document(doc_id: int, db: Session = Depends(get_db), current: User = Depends(get_current_user)):
    doc = db.query(MedicalDocument).filter(MedicalDocument.id == doc_id).first()
    if not doc: raise HTTPException(status_code=404, detail="Not found")
    patient = db.query(Patient).filter(Patient.id == doc.patient_id).first()
    _check_access(db, current, patient)
    job = doc.processing_job
    return {
        "id": doc.id, "patient_id": doc.patient_id, "original_filename": doc.original_filename,
        "content_type": doc.content_type, "file_size": doc.file_size, "doc_type": doc.doc_type,
        "status": doc.status, "created_at": doc.created_at,
        "summary": job.summary if job else None,
        "classification": job.classification if job else None,
        "confidence": job.confidence if job else None,
        "extracted_entities": job.extracted_entities if job else None,
        "ocr_text": job.ocr_text if job else None,
        "processing_status": job.status if job else None,
        "error_message": job.error_message if job else None,
        "source_document_id": doc.id
    }

@router.get("/documents/{doc_id}/download")
def download_document(doc_id: int, request: Request, db: Session = Depends(get_db), current: User = Depends(get_current_user)):
    doc = db.query(MedicalDocument).filter(MedicalDocument.id == doc_id).first()
    if not doc: raise HTTPException(status_code=404, detail="Not found")
    patient = db.query(Patient).filter(Patient.id == doc.patient_id).first()
    _check_access(db, current, patient)
    if not os.path.exists(doc.file_path):
        raise HTTPException(status_code=404, detail="File missing on storage")
    log_audit(db, user_id=current.id, organization_id=current.organization_id, action="document.download", resource_type="medical_document", resource_id=doc.id, patient_id=doc.patient_id, ip=request.client.host if request.client else None)
    return FileResponse(doc.file_path, filename=doc.original_filename, media_type=doc.content_type)


