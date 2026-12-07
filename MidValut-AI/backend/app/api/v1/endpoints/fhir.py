from fastapi import APIRouter, Depends, HTTPException, Request, Body
from sqlalchemy.orm import Session
from typing import Any, Dict
import json
from app.db.session import get_db
from app.core.security import get_current_user, require_roles
from app.models.patient import Patient
from app.models.audit import FHIRResource
from app.models.user import User
from app.services.fhir import bundle_for_patient, validate_resource, store_fhir_resource, import_resource, patient_to_fhir
from app.services.audit import log_audit

router = APIRouter()

def _check_access(db: Session, current: User, patient: Patient):
    if current.role.name == "Super Admin": return
    if patient.organization_id != current.organization_id:
        from app.models.consent import PatientConsent
        consent = db.query(PatientConsent).filter(PatientConsent.patient_id==patient.id, PatientConsent.granted_to_org_id==current.organization_id, PatientConsent.status=="active").first()
        if not consent:
            raise HTTPException(status_code=403, detail="Access denied")

@router.get("/fhir/patient/{patient_id}/export")
def export_patient(patient_id: int, request: Request, db: Session = Depends(get_db), current: User = Depends(get_current_user)):
    p = db.query(Patient).filter(Patient.id == patient_id).first()
    if not p: raise HTTPException(status_code=404, detail="Patient not found")
    _check_access(db, current, p)
    bundle = bundle_for_patient(db, p)
    # store exported resources mapping
    for entry in bundle.get("entry", []):
        res = entry.get("resource")
        if res:
            store_fhir_resource(db, res, source="internal", patient_id=p.id)
    log_audit(db, user_id=current.id, organization_id=current.organization_id, action="fhir.export", resource_type="Patient", resource_id=p.id, patient_id=p.id, ip=request.client.host if request.client else None)
    return bundle

@router.post("/fhir/validate")
def validate(payload: Dict[str, Any] = Body(...), db: Session = Depends(get_db), current: User = Depends(get_current_user)):
    errors = validate_resource(payload)
    return {"valid": len(errors) == 0, "errors": errors, "resourceType": payload.get("resourceType")}

@router.post("/fhir/import")
def import_fhir(request: Request, payload: Dict[str, Any] = Body(...), db: Session = Depends(get_db), current=Depends(require_roles("Super Admin","Hospital Admin","Medical Records Officer"))):
    # accept Bundle or single resource
    results = []
    if payload.get("resourceType") == "Bundle":
        for entry in payload.get("entry", []):
            res = entry.get("resource")
            if res:
                results.append(import_resource(db, res, current.organization_id or 1))
    else:
        results.append(import_resource(db, payload, current.organization_id or 1))
    log_audit(db, user_id=current.id, organization_id=current.organization_id, action="fhir.import", resource_type="FHIR", resource_id=None, details=json.dumps({"count": len(results)}), ip=request.client.host if request.client else None)
    return {"results": results}

@router.get("/fhir/resources")
def list_fhir_resources(resource_type: str = None, patient_id: int = None, db: Session = Depends(get_db), current: User = Depends(get_current_user)):
    q = db.query(FHIRResource)
    if resource_type: q = q.filter(FHIRResource.resource_type == resource_type)
    if patient_id: q = q.filter(FHIRResource.patient_id == patient_id)
    rows = q.order_by(FHIRResource.updated_at.desc()).limit(200).all()
    return [{"id": r.id, "resource_type": r.resource_type, "fhir_id": r.fhir_id, "internal_id": r.internal_id, "patient_id": r.patient_id, "version": r.version, "source": r.source, "updated_at": r.updated_at} for r in rows]
