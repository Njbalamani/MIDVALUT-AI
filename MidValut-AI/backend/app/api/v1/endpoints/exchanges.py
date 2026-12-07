from fastapi import APIRouter, Depends, HTTPException, Request
from sqlalchemy.orm import Session
from typing import List
from datetime import datetime, timezone
from app.db.session import get_db
from app.core.security import get_current_user, require_roles
from app.models.consent import RecordExchangeRequest, PatientConsent
from app.models.patient import Patient
from app.models.user import User
from app.schemas.common import ExchangeCreate, ExchangeOut, ExchangeResolve
from app.services.audit import log_audit

router = APIRouter()

@router.get("/exchanges", response_model=List[ExchangeOut])
def list_exchanges(db: Session = Depends(get_db), current: User = Depends(get_current_user)):
    q = db.query(RecordExchangeRequest)
    if current.role.name != "Super Admin":
        from sqlalchemy import or_
        q = q.filter(or_(RecordExchangeRequest.requesting_org_id == current.organization_id,
                         RecordExchangeRequest.target_org_id == current.organization_id))
    return q.order_by(RecordExchangeRequest.created_at.desc()).all()

@router.post("/exchanges", response_model=ExchangeOut)
def create_exchange(payload: ExchangeCreate, request: Request, db: Session = Depends(get_db), current=Depends(require_roles("Super Admin","Hospital Admin","Doctor","Medical Records Officer"))):
    patient = db.query(Patient).filter(Patient.id == payload.patient_id).first()
    if not patient: raise HTTPException(status_code=404, detail="Patient not found")
    if current.role.name != "Super Admin" and payload.requesting_org_id != current.organization_id:
        raise HTTPException(status_code=403, detail="Can only request from your organization")
    # require consent from patient owner org to requesting org
    consent = db.query(PatientConsent).filter(
        PatientConsent.patient_id == payload.patient_id,
        PatientConsent.granted_to_org_id == payload.requesting_org_id,
        PatientConsent.status == "active"
    ).first()
    if not consent and current.role.name != "Super Admin":
        raise HTTPException(status_code=400, detail="No active patient consent for requesting organization")
    ex = RecordExchangeRequest(**payload.model_dump(), requested_by=current.id, status="pending")
    db.add(ex); db.commit(); db.refresh(ex)
    log_audit(db, user_id=current.id, organization_id=current.organization_id, action="exchange.request", resource_type="exchange", resource_id=ex.id, patient_id=payload.patient_id)
    from app.models.notification import Notification
    db.add(Notification(organization_id=payload.target_org_id, title="New record exchange request", message=f"Exchange request #{ex.id} for patient {patient.mrn} is pending review.", type="exchange", link="/exchanges"))
    db.commit()
    return ex

@router.post("/exchanges/{exchange_id}/resolve", response_model=ExchangeOut)
def resolve_exchange(exchange_id: int, payload: ExchangeResolve, request: Request, db: Session = Depends(get_db), current=Depends(require_roles("Super Admin","Hospital Admin","Medical Records Officer"))):
    ex = db.query(RecordExchangeRequest).filter(RecordExchangeRequest.id == exchange_id).first()
    if not ex: raise HTTPException(status_code=404, detail="Not found")
    if current.role.name != "Super Admin" and ex.target_org_id != current.organization_id:
        raise HTTPException(status_code=403, detail="Only target organization can resolve")
    if payload.status not in ("approved","rejected"):
        raise HTTPException(status_code=400, detail="Invalid status")
    ex.status = payload.status
    ex.response_notes = payload.response_notes
    ex.resolved_at = datetime.utcnow()
    db.commit(); db.refresh(ex)
    log_audit(db, user_id=current.id, organization_id=current.organization_id, action=f"exchange.{payload.status}", resource_type="exchange", resource_id=ex.id, patient_id=ex.patient_id)
    return ex


