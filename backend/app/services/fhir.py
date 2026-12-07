import json, uuid
from datetime import datetime, timezone
from sqlalchemy.orm import Session
from app.models.patient import Patient
from app.models.clinical import Encounter, Observation, Condition, Medication, DiagnosticReport
from app.models.document import MedicalDocument
from app.models.audit import FHIRResource
from app.models.user import Organization

SUPPORTED = {"Patient","Practitioner","Organization","Encounter","Observation","Condition","MedicationRequest","DiagnosticReport","DocumentReference"}

def _now(): return datetime.utcnow().isoformat()

def patient_to_fhir(p: Patient) -> dict:
    return {
        "resourceType": "Patient",
        "id": p.fhir_id or f"pat-{p.id}",
        "identifier": [{"system":"urn:medvault:mrn","value": p.mrn}],
        "name": [{"family": p.last_name, "given": [p.first_name]}],
        "gender": (p.gender or "unknown").lower(),
        "birthDate": p.dob.isoformat() if p.dob else None,
        "telecom": ([{"system":"phone","value":p.phone}] if p.phone else []) + ([{"system":"email","value":p.email}] if p.email else []),
        "address": [{"text": p.address}] if p.address else [],
        "managingOrganization": {"reference": f"Organization/{p.organization.fhir_id}"} if p.organization and p.organization.fhir_id else None
    }

def org_to_fhir(o: Organization) -> dict:
    return {"resourceType":"Organization","id": o.fhir_id or f"org-{o.id}","name": o.name, "type":[{"text": o.org_type}]}

def encounter_to_fhir(e: Encounter) -> dict:
    return {
        "resourceType":"Encounter","id": e.fhir_id or f"enc-{e.id}",
        "status": e.status or "finished",
        "class": {"code": e.encounter_type or "consultation"},
        "subject": {"reference": f"Patient/{e.patient.fhir_id}"} if e.patient and e.patient.fhir_id else None,
        "reasonCode": [{"text": e.reason}] if e.reason else [],
        "period": {"start": e.start_time.isoformat() if e.start_time else None, "end": e.end_time.isoformat() if e.end_time else None}
    }

def observation_to_fhir(o: Observation) -> dict:
    return {
        "resourceType":"Observation","id": o.fhir_id or f"obs-{o.id}",
        "status":"final",
        "code": {"text": o.display, "coding":[{"code": o.code}] if o.code else []},
        "subject": {"reference": f"Patient/{o.patient.fhir_id}"} if o.patient and o.patient.fhir_id else None,
        "valueString": f"{o.value or ''} {o.unit or ''}".strip(),
        "effectiveDateTime": o.effective_at.isoformat() if o.effective_at else None
    }

def condition_to_fhir(c: Condition) -> dict:
    return {
        "resourceType":"Condition","id": c.fhir_id or f"cond-{c.id}",
        "clinicalStatus":{"text": c.clinical_status},
        "code":{"text": c.name, "coding":[{"code": c.code}] if c.code else []},
        "subject":{"reference": f"Patient/{c.patient.fhir_id}"} if c.patient and c.patient.fhir_id else None
    }

def medication_to_fhir(m: Medication) -> dict:
    return {
        "resourceType":"MedicationRequest","id": m.fhir_id or f"med-{m.id}",
        "status": m.status or "active",
        "intent":"order",
        "medicationCodeableConcept":{"text": m.name},
        "subject":{"reference": f"Patient/{m.patient.fhir_id}"} if m.patient and m.patient.fhir_id else None,
        "dosageInstruction":[{"text": m.dosage}] if m.dosage else []
    }

def diagnostic_report_to_fhir(d: DiagnosticReport) -> dict:
    return {
        "resourceType":"DiagnosticReport","id": d.fhir_id or f"dr-{d.id}",
        "status": d.status or "final",
        "code":{"text": d.title, "coding":[{"code": d.code}] if d.code else []},
        "subject":{"reference": f"Patient/{d.patient.fhir_id}"} if d.patient and d.patient.fhir_id else None,
        "conclusion": d.conclusion,
        "issued": d.issued_at.isoformat() if d.issued_at else None
    }

def document_to_fhir(doc: MedicalDocument) -> dict:
    return {
        "resourceType":"DocumentReference","id": doc.fhir_id or f"docref-{doc.id}",
        "status":"current",
        "type":{"text": doc.doc_type},
        "subject":{"reference": f"Patient/{doc.patient.fhir_id}"} if doc.patient and doc.patient.fhir_id else None,
        "date": doc.created_at.isoformat() if doc.created_at else None,
        "description": doc.original_filename,
        "content":[{"attachment":{"contentType": doc.content_type, "title": doc.original_filename}}]
    }

def bundle_for_patient(db: Session, patient: Patient) -> dict:
    entries = [{"resource": patient_to_fhir(patient)}]
    for e in db.query(Encounter).filter(Encounter.patient_id==patient.id).all(): entries.append({"resource": encounter_to_fhir(e)})
    for o in db.query(Observation).filter(Observation.patient_id==patient.id).all(): entries.append({"resource": observation_to_fhir(o)})
    for c in db.query(Condition).filter(Condition.patient_id==patient.id).all(): entries.append({"resource": condition_to_fhir(c)})
    for m in db.query(Medication).filter(Medication.patient_id==patient.id).all(): entries.append({"resource": medication_to_fhir(m)})
    for d in db.query(DiagnosticReport).filter(DiagnosticReport.patient_id==patient.id).all(): entries.append({"resource": diagnostic_report_to_fhir(d)})
    for doc in db.query(MedicalDocument).filter(MedicalDocument.patient_id==patient.id).all(): entries.append({"resource": document_to_fhir(doc)})
    return {"resourceType":"Bundle","type":"collection","timestamp": _now(), "entry": entries}

def validate_resource(resource: dict) -> list[str]:
    errors = []
    if not isinstance(resource, dict):
        return ["Resource must be a JSON object"]
    rtype = resource.get("resourceType")
    if not rtype: errors.append("Missing resourceType")
    elif rtype not in SUPPORTED: errors.append(f"Unsupported resourceType: {rtype}")
    if not resource.get("id"): errors.append("Missing id")
    # type-specific required checks
    if rtype == "Patient":
        if not resource.get("name"): errors.append("Patient.name is required")
    if rtype == "Observation":
        if not resource.get("code"): errors.append("Observation.code is required")
        if not resource.get("status"): errors.append("Observation.status is required")
    if rtype == "Condition":
        if not resource.get("code"): errors.append("Condition.code is required")
        if not resource.get("subject"): errors.append("Condition.subject is required")
    if rtype == "MedicationRequest":
        if not resource.get("status"): errors.append("MedicationRequest.status is required")
        if not resource.get("intent"): errors.append("MedicationRequest.intent is required")
    if rtype == "DiagnosticReport":
        if not resource.get("code"): errors.append("DiagnosticReport.code is required")
        if not resource.get("status"): errors.append("DiagnosticReport.status is required")
    if rtype == "Encounter":
        if not resource.get("status"): errors.append("Encounter.status is required")
    return errors

def store_fhir_resource(db: Session, resource: dict, source: str, patient_id: int = None, internal_id: int = None):
    rtype = resource.get("resourceType", "Unknown")
    fid = resource.get("id") or str(uuid.uuid4())
    existing = db.query(FHIRResource).filter(FHIRResource.resource_type==rtype, FHIRResource.fhir_id==fid, FHIRResource.source==source).first()
    if existing:
        existing.resource_json = json.dumps(resource)
        existing.version += 1
        existing.updated_at = datetime.utcnow()
        existing.patient_id = patient_id
    else:
        db.add(FHIRResource(resource_type=rtype, fhir_id=fid, internal_id=internal_id, patient_id=patient_id, version=1, resource_json=json.dumps(resource), source=source))
    db.commit()

def import_resource(db: Session, resource: dict, current_org_id: int) -> dict:
    errors = validate_resource(resource)
    if errors:
        return {"ok": False, "errors": errors}
    rtype = resource["resourceType"]
    # Handle Patient import (minimal mapping) and generic storage for others
    created_id = None
    if rtype == "Patient":
        name = (resource.get("name") or [{}])[0]
        given = (name.get("given") or ["Unknown"])[0]
        family = name.get("family") or "Unknown"
        mrn = None
        for ident in resource.get("identifier", []):
            if ident.get("value"): mrn = ident["value"]; break
        mrn = mrn or f"IMP-{uuid.uuid4().hex[:8].upper()}"
        from app.models.patient import Patient
        existing = db.query(Patient).filter(Patient.mrn == mrn).first()
        if not existing:
            p = Patient(mrn=mrn, first_name=given, last_name=family, dob=datetime(1990,1,1).date(),
                        gender=resource.get("gender"), organization_id=current_org_id,
                        fhir_id=resource.get("id"))
            # try parse dob
            if resource.get("birthDate"):
                try: p.dob = datetime.fromisoformat(resource["birthDate"]).date()
                except: pass
            db.add(p); db.commit(); db.refresh(p)
            created_id = p.id
            store_fhir_resource(db, resource, source="imported", patient_id=p.id, internal_id=p.id)
            return {"ok": True, "resourceType": rtype, "action": "created", "internal_id": p.id}
        else:
            store_fhir_resource(db, resource, source="imported", patient_id=existing.id, internal_id=existing.id)
            return {"ok": True, "resourceType": rtype, "action": "linked_existing", "internal_id": existing.id}
    else:
        # store as imported resource record (generic)
        # attempt to resolve patient reference
        patient_id = None
        subj = resource.get("subject", {}).get("reference", "")
        if subj.startswith("Patient/"):
            fid = subj.split("/",1)[1]
            from app.models.patient import Patient
            p = db.query(Patient).filter(Patient.fhir_id == fid).first()
            if p: patient_id = p.id
        store_fhir_resource(db, resource, source="imported", patient_id=patient_id)
        return {"ok": True, "resourceType": rtype, "action": "stored"}

