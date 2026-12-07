from fastapi import APIRouter, Depends, HTTPException, Request
from sqlalchemy.orm import Session
from typing import List
from datetime import datetime, timezone
from app.db.session import get_db
from app.core.security import get_current_user, require_roles
from app.models.consent import PatientConsent
from app.models.patient import Patient
from app.models.user import User
from app.schemas.common import ConsentCreate, ConsentOut
from app.services.audit import log_audit

router = APIRouter()

@router.get("/consents", response_model=List[ConsentOut])
def list_consents(patient_id: int = None, db: Session = Depends(get_db), current: User = Depends(get_current_user)):
    q = db.query(PatientConsent)
    if current.role.name != "Super Admin":
        # see consents related to own org or own patients
        from sqlalchemy import or_
        q = q.join(Patient, Patient.id == PatientConsent.patient_id).filter(
            or_(Patient.organization_id == current.organization_id, PatientConsent.granted_to_org_id == current.organization_id)
        )
    if patient_id:
        q = q.filter(PatientConsent.patient_id == patient_id)
    # auto-expire
    now = datetime.utcnow()
    rows = q.order_by(PatientConsent.granted_at.desc()).all()
    changed = False
    for c in rows:
        if c.status == "active" and c.expires_at and c.expires_at < now:
            c.status = "expired"; changed = True
    if changed: db.commit()
    return rows

@router.post("/consents", response_model=ConsentOut)
def create_consent(payload: ConsentCreate, request: Request, db: Session = Depends(get_db), current=Depends(require_roles("Super Admin","Hospital Admin","Medical Records Officer","Patient"))):
    p = db.query(Patient).filter(Patient.id == payload.patient_id).first()
    if not p: raise HTTPException(status_code=404, detail="Patient not found")
    if current.role.name != "Super Admin" and p.organization_id != current.organization_id:
        # allow patient role only for self? simplified: require org ownership
        raise HTTPException(status_code=403, detail="Cannot create consent for another organization patient")
    c = PatientConsent(**payload.model_dump(), status="active", created_by=current.id)
    db.add(c); db.commit(); db.refresh(c)
    log_audit(db, user_id=current.id, organization_id=current.organization_id, action="consent.grant", resource_type="consent", resource_id=c.id, patient_id=p.id, ip=request.client.host if request.client else None)
    return c

@router.post("/consents/{consent_id}/revoke", response_model=ConsentOut)
def revoke_consent(consent_id: int, request: Request, db: Session = Depends(get_db), current=Depends(require_roles("Super Admin","Hospital Admin","Medical Records Officer","Patient"))):
    c = db.query(PatientConsent).filter(PatientConsent.id == consent_id).first()
    if not c: raise HTTPException(status_code=404, detail="Consent not found")
    p = db.query(Patient).filter(Patient.id == c.patient_id).first()
    if current.role.name != "Super Admin" and p.organization_id != current.organization_id:
        raise HTTPException(status_code=403, detail="Access denied")
    c.status = "revoked"
    c.revoked_at = datetime.utcnow()
    db.commit(); db.refresh(c)
    log_audit(db, user_id=current.id, organization_id=current.organization_id, action="consent.revoke", resource_type="consent", resource_id=c.id, patient_id=c.patient_id, ip=request.client.host if request.client else None)
    return c

