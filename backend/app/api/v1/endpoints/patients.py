from fastapi import APIRouter, Depends, HTTPException, Request, Query
from sqlalchemy.orm import Session
from typing import List, Optional
import uuid
from app.db.session import get_db
from app.models.patient import Patient, Practitioner
from app.models.clinical import Encounter, MedicalRecord, Condition, Allergy, Observation, Medication, DiagnosticReport
from app.models.consent import PatientConsent
from app.schemas.common import (PatientCreate, PatientOut, PatientUpdate, EncounterCreate, EncounterOut,
    MedicalRecordCreate, MedicalRecordOut, ConditionCreate, ConditionOut, AllergyCreate, AllergyOut,
    ObservationCreate, ObservationOut, MedicationCreate, MedicationOut, DiagnosticReportCreate, DiagnosticReportOut)
from app.core.security import get_current_user, require_roles
from app.services.audit import log_audit
from app.models.user import User

router = APIRouter()

def _check_org_access(current: User, org_id: int):
    if current.role.name == "Super Admin":
        return
    if current.organization_id != org_id:
        raise HTTPException(status_code=403, detail="Cross-organization access denied")

def _patient_accessible(db: Session, current: User, patient: Patient) -> bool:
    if current.role.name == "Super Admin":
        return True
    if patient.organization_id == current.organization_id:
        return True
    # allow if active consent grants access to current org
    consent = db.query(PatientConsent).filter(
        PatientConsent.patient_id == patient.id,
        PatientConsent.granted_to_org_id == current.organization_id,
        PatientConsent.status == "active"
    ).first()
    return consent is not None

def _get_patient_or_403(db: Session, current: User, patient_id: int) -> Patient:
    p = db.query(Patient).filter(Patient.id == patient_id).first()
    if not p: raise HTTPException(status_code=404, detail="Patient not found")
    if not _patient_accessible(db, current, p):
        raise HTTPException(status_code=403, detail="Access denied by organization/consent policy")
    return p

@router.get("/patients", response_model=List[PatientOut])
def list_patients(q: Optional[str] = None, db: Session = Depends(get_db), current: User = Depends(get_current_user)):
    query = db.query(Patient)
    if current.role.name != "Super Admin":
        # own org patients plus consented
        consented_ids = [c.patient_id for c in db.query(PatientConsent).filter(PatientConsent.granted_to_org_id == current.organization_id, PatientConsent.status == "active").all()]
        from sqlalchemy import or_, func
        query = query.filter(or_(Patient.organization_id == current.organization_id, Patient.id.in_(consented_ids or [-1])))
    if q:
        like = f"%{q}%"
        from sqlalchemy import or_, func
        query = query.filter(or_(func.lower(Patient.first_name).like(func.lower(like)), func.lower(Patient.last_name).like(func.lower(like)), func.lower(Patient.mrn).like(func.lower(like))))
    return query.order_by(Patient.id.desc()).limit(200).all()

@router.post("/patients", response_model=PatientOut)
def create_patient(payload: PatientCreate, request: Request, db: Session = Depends(get_db), current=Depends(require_roles("Super Admin","Hospital Admin","Medical Records Officer"))):
    _check_org_access(current, payload.organization_id)
    if db.query(Patient).filter(Patient.mrn == payload.mrn).first():
        raise HTTPException(status_code=400, detail="MRN already exists")
    p = Patient(**payload.model_dump(), fhir_id=f"pat-{uuid.uuid4().hex[:10]}")
    db.add(p); db.commit(); db.refresh(p)
    log_audit(db, user_id=current.id, organization_id=current.organization_id, action="patient.create", resource_type="patient", resource_id=p.id, patient_id=p.id, ip=request.client.host if request.client else None)
    return p

@router.get("/patients/{patient_id}", response_model=PatientOut)
def get_patient(patient_id: int, request: Request, db: Session = Depends(get_db), current: User = Depends(get_current_user)):
    p = _get_patient_or_403(db, current, patient_id)
    log_audit(db, user_id=current.id, organization_id=current.organization_id, action="patient.view", resource_type="patient", resource_id=p.id, patient_id=p.id, ip=request.client.host if request.client else None)
    return p

@router.patch("/patients/{patient_id}", response_model=PatientOut)
def update_patient(patient_id: int, payload: PatientUpdate, db: Session = Depends(get_db), current=Depends(require_roles("Super Admin","Hospital Admin","Medical Records Officer","Doctor"))):
    p = db.query(Patient).filter(Patient.id == patient_id).first()
    if not p: raise HTTPException(status_code=404, detail="Patient not found")
    _check_org_access(current, p.organization_id)
    for k,v in payload.model_dump(exclude_unset=True).items(): setattr(p, k, v)
    db.commit(); db.refresh(p)
    log_audit(db, user_id=current.id, organization_id=current.organization_id, action="patient.update", resource_type="patient", resource_id=p.id, patient_id=p.id)
    return p

# --- nested clinical resources ---
@router.get("/patients/{patient_id}/encounters", response_model=List[EncounterOut])
def list_encounters(patient_id: int, db: Session = Depends(get_db), current: User = Depends(get_current_user)):
    _get_patient_or_403(db, current, patient_id)
    return db.query(Encounter).filter(Encounter.patient_id == patient_id).order_by(Encounter.start_time.desc()).all()

@router.post("/encounters", response_model=EncounterOut)
def create_encounter(payload: EncounterCreate, db: Session = Depends(get_db), current=Depends(require_roles("Super Admin","Hospital Admin","Doctor","Nurse"))):
    _check_org_access(current, payload.organization_id)
    e = Encounter(**payload.model_dump(), fhir_id=f"enc-{uuid.uuid4().hex[:10]}")
    db.add(e); db.commit(); db.refresh(e)
    log_audit(db, user_id=current.id, organization_id=current.organization_id, action="encounter.create", resource_type="encounter", resource_id=e.id, patient_id=e.patient_id)
    return e

@router.get("/patients/{patient_id}/records", response_model=List[MedicalRecordOut])
def list_records(patient_id: int, db: Session = Depends(get_db), current: User = Depends(get_current_user)):
    _get_patient_or_403(db, current, patient_id)
    return db.query(MedicalRecord).filter(MedicalRecord.patient_id == patient_id).order_by(MedicalRecord.created_at.desc()).all()

@router.post("/records", response_model=MedicalRecordOut)
def create_record(payload: MedicalRecordCreate, db: Session = Depends(get_db), current=Depends(require_roles("Super Admin","Hospital Admin","Doctor","Nurse","Medical Records Officer"))):
    _check_org_access(current, payload.organization_id)
    r = MedicalRecord(**payload.model_dump(), created_by=current.id, fhir_id=f"doc-{uuid.uuid4().hex[:10]}")
    db.add(r); db.commit(); db.refresh(r)
    log_audit(db, user_id=current.id, organization_id=current.organization_id, action="record.create", resource_type="medical_record", resource_id=r.id, patient_id=r.patient_id)
    return r

@router.get("/patients/{patient_id}/conditions", response_model=List[ConditionOut])
def list_conditions(patient_id: int, db: Session = Depends(get_db), current: User = Depends(get_current_user)):
    _get_patient_or_403(db, current, patient_id)
    return db.query(Condition).filter(Condition.patient_id == patient_id).all()

@router.post("/conditions", response_model=ConditionOut)
def create_condition(payload: ConditionCreate, db: Session = Depends(get_db), current=Depends(require_roles("Super Admin","Hospital Admin","Doctor"))):
    p = db.query(Patient).filter(Patient.id == payload.patient_id).first()
    if not p: raise HTTPException(status_code=404, detail="Patient not found")
    _check_org_access(current, p.organization_id)
    c = Condition(**payload.model_dump(), fhir_id=f"cond-{uuid.uuid4().hex[:10]}")
    db.add(c); db.commit(); db.refresh(c)
    return c

@router.get("/patients/{patient_id}/allergies", response_model=List[AllergyOut])
def list_allergies(patient_id: int, db: Session = Depends(get_db), current: User = Depends(get_current_user)):
    _get_patient_or_403(db, current, patient_id)
    return db.query(Allergy).filter(Allergy.patient_id == patient_id).all()

@router.post("/allergies", response_model=AllergyOut)
def create_allergy(payload: AllergyCreate, db: Session = Depends(get_db), current=Depends(require_roles("Super Admin","Hospital Admin","Doctor","Nurse"))):
    p = db.query(Patient).filter(Patient.id == payload.patient_id).first()
    if not p: raise HTTPException(status_code=404, detail="Patient not found")
    _check_org_access(current, p.organization_id)
    a = Allergy(**payload.model_dump())
    db.add(a); db.commit(); db.refresh(a)
    return a

@router.get("/patients/{patient_id}/observations", response_model=List[ObservationOut])
def list_observations(patient_id: int, db: Session = Depends(get_db), current: User = Depends(get_current_user)):
    _get_patient_or_403(db, current, patient_id)
    return db.query(Observation).filter(Observation.patient_id == patient_id).order_by(Observation.effective_at.desc()).all()

@router.post("/observations", response_model=ObservationOut)
def create_observation(payload: ObservationCreate, db: Session = Depends(get_db), current=Depends(require_roles("Super Admin","Hospital Admin","Doctor","Nurse"))):
    p = db.query(Patient).filter(Patient.id == payload.patient_id).first()
    if not p: raise HTTPException(status_code=404, detail="Patient not found")
    _check_org_access(current, p.organization_id)
    o = Observation(**payload.model_dump(), fhir_id=f"obs-{uuid.uuid4().hex[:10]}")
    db.add(o); db.commit(); db.refresh(o)
    return o

@router.get("/patients/{patient_id}/medications", response_model=List[MedicationOut])
def list_medications(patient_id: int, db: Session = Depends(get_db), current: User = Depends(get_current_user)):
    _get_patient_or_403(db, current, patient_id)
    return db.query(Medication).filter(Medication.patient_id == patient_id).all()

@router.post("/medications", response_model=MedicationOut)
def create_medication(payload: MedicationCreate, db: Session = Depends(get_db), current=Depends(require_roles("Super Admin","Hospital Admin","Doctor"))):
    p = db.query(Patient).filter(Patient.id == payload.patient_id).first()
    if not p: raise HTTPException(status_code=404, detail="Patient not found")
    _check_org_access(current, p.organization_id)
    m = Medication(**payload.model_dump(), fhir_id=f"med-{uuid.uuid4().hex[:10]}")
    db.add(m); db.commit(); db.refresh(m)
    return m

@router.get("/patients/{patient_id}/diagnostic-reports", response_model=List[DiagnosticReportOut])
def list_reports(patient_id: int, db: Session = Depends(get_db), current: User = Depends(get_current_user)):
    _get_patient_or_403(db, current, patient_id)
    return db.query(DiagnosticReport).filter(DiagnosticReport.patient_id == patient_id).order_by(DiagnosticReport.issued_at.desc()).all()

@router.post("/diagnostic-reports", response_model=DiagnosticReportOut)
def create_report(payload: DiagnosticReportCreate, db: Session = Depends(get_db), current=Depends(require_roles("Super Admin","Hospital Admin","Doctor"))):
    p = db.query(Patient).filter(Patient.id == payload.patient_id).first()
    if not p: raise HTTPException(status_code=404, detail="Patient not found")
    _check_org_access(current, p.organization_id)
    r = DiagnosticReport(**payload.model_dump(), fhir_id=f"dr-{uuid.uuid4().hex[:10]}")
    db.add(r); db.commit(); db.refresh(r)
    return r

@router.get("/patients/{patient_id}/timeline")
def patient_timeline(patient_id: int, db: Session = Depends(get_db), current: User = Depends(get_current_user)):
    _get_patient_or_403(db, current, patient_id)
    events = []
    for e in db.query(Encounter).filter(Encounter.patient_id == patient_id).all():
        events.append({"type":"encounter","date": e.start_time.isoformat() if e.start_time else None, "title": f"Encounter: {e.encounter_type}", "detail": e.reason})
    for r in db.query(MedicalRecord).filter(MedicalRecord.patient_id == patient_id).all():
        events.append({"type":"record","date": r.created_at.isoformat() if r.created_at else None, "title": r.title, "detail": r.record_type})
    for o in db.query(Observation).filter(Observation.patient_id == patient_id).all():
        events.append({"type":"observation","date": o.effective_at.isoformat() if o.effective_at else None, "title": o.display, "detail": f"{o.value or ''} {o.unit or ''}".strip()})
    for d in db.query(DiagnosticReport).filter(DiagnosticReport.patient_id == patient_id).all():
        events.append({"type":"diagnostic_report","date": d.issued_at.isoformat() if d.issued_at else None, "title": d.title, "detail": d.status})
    events.sort(key=lambda x: x["date"] or "", reverse=True)
    return events

