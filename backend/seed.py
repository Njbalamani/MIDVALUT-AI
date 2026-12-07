import uuid
from datetime import datetime, timedelta, timezone, date
from sqlalchemy.orm import Session
from app.db.session import SessionLocal, engine, Base
from app import models
from app.models.user import Role, Permission, Organization, User
from app.models.patient import Patient, Practitioner
from app.models.clinical import Encounter, MedicalRecord, Condition, Allergy, Observation, Medication, DiagnosticReport
from app.models.document import MedicalDocument, DocumentProcessingJob
from app.models.consent import PatientConsent, RecordExchangeRequest
from app.core.security import get_password_hash

ROLES = [
    ("Super Admin", "Full system access"),
    ("Hospital Admin", "Manages hospital users and settings"),
    ("Doctor", "Clinical access to patient records"),
    ("Nurse", "Nursing access to patient records"),
    ("Medical Records Officer", "Manages records and exchanges"),
    ("Patient", "Patient portal access"),
]

def seed():
    Base.metadata.create_all(bind=engine)
    db: Session = SessionLocal()
    try:
        # roles
        role_map = {}
        for name, desc in ROLES:
            r = db.query(Role).filter(Role.name == name).first()
            if not r:
                r = Role(name=name, description=desc)
                db.add(r); db.commit(); db.refresh(r)
            role_map[name] = r

        def ensure_org(name, org_type, email):
            o = db.query(Organization).filter(Organization.name == name).first()
            if not o:
                o = Organization(name=name, org_type=org_type, address="100 Health Ave, Metro City",
                                 contact_email=email, phone="+1-555-0100", fhir_id=f"org-{uuid.uuid4().hex[:10]}")
                db.add(o); db.commit(); db.refresh(o)
            return o

        org1 = ensure_org("General Hospital", "hospital", "admin@generalhospital.example")
        org2 = ensure_org("City Medical Center", "hospital", "admin@citymedical.example")

        def ensure_user(email, name, role, org_id, password="Password123!"):
            u = db.query(User).filter(User.email == email).first()
            if not u:
                u = User(email=email, full_name=name, hashed_password=get_password_hash(password),
                         role_id=role_map[role].id, organization_id=org_id, is_active=True)
                db.add(u); db.commit(); db.refresh(u)
            return u

        admin = ensure_user("admin@medvault.local", "System Admin", "Super Admin", None)
        hosp_admin = ensure_user("hospital.admin@generalhospital.example", "Alice Carter", "Hospital Admin", org1.id)
        doctor = ensure_user("dr.smith@generalhospital.example", "Dr. John Smith", "Doctor", org1.id)
        nurse = ensure_user("nurse.jane@generalhospital.example", "Jane Lee", "Nurse", org1.id)
        mro = ensure_user("records@generalhospital.example", "Mark Rivera", "Medical Records Officer", org1.id)
        doctor2 = ensure_user("dr.patel@citymedical.example", "Dr. Priya Patel", "Doctor", org2.id)

        # practitioners
        if not db.query(Practitioner).filter(Practitioner.user_id == doctor.id).first():
            db.add(Practitioner(user_id=doctor.id, full_name=doctor.full_name, specialty="Internal Medicine", license_number="LIC-1001", organization_id=org1.id, fhir_id=f"prac-{uuid.uuid4().hex[:10]}"))
        if not db.query(Practitioner).filter(Practitioner.user_id == doctor2.id).first():
            db.add(Practitioner(user_id=doctor2.id, full_name=doctor2.full_name, specialty="Cardiology", license_number="LIC-2001", organization_id=org2.id, fhir_id=f"prac-{uuid.uuid4().hex[:10]}"))
        db.commit()

        # patients
        sample_patients = [
            dict(mrn="MRN-1001", first_name="Emily", last_name="Johnson", dob=date(1985,4,12), gender="female", phone="+1-555-1001", email="emily.johnson@example.test", address="12 Oak St, Metro City", emergency_contact_name="Michael Johnson", emergency_contact_phone="+1-555-1002", blood_type="A+", organization_id=org1.id),
            dict(mrn="MRN-1002", first_name="Robert", last_name="Williams", dob=date(1972,9,30), gender="male", phone="+1-555-1003", email="robert.williams@example.test", address="88 Pine Ave, Metro City", emergency_contact_name="Sarah Williams", emergency_contact_phone="+1-555-1004", blood_type="O-", organization_id=org1.id),
            dict(mrn="MRN-2001", first_name="Sophia", last_name="Martinez", dob=date(1990,1,5), gender="female", phone="+1-555-2001", email="sophia.martinez@example.test", address="5 River Rd, Metro City", emergency_contact_name="Luis Martinez", emergency_contact_phone="+1-555-2002", blood_type="B+", organization_id=org2.id),
        ]
        patient_objs = []
        for sp in sample_patients:
            p = db.query(Patient).filter(Patient.mrn == sp["mrn"]).first()
            if not p:
                p = Patient(**sp, fhir_id=f"pat-{uuid.uuid4().hex[:10]}")
                db.add(p); db.commit(); db.refresh(p)
            patient_objs.append(p)

        p1, p2, p3 = patient_objs

        # clinical data for p1
        if not db.query(Encounter).filter(Encounter.patient_id == p1.id).first():
            enc = Encounter(patient_id=p1.id, practitioner_id=1, organization_id=org1.id, encounter_type="consultation", status="finished", reason="Annual checkup", start_time=datetime.utcnow()-timedelta(days=10), notes="Routine annual checkup. Patient reports mild fatigue.", fhir_id=f"enc-{uuid.uuid4().hex[:10]}")
            db.add(enc); db.commit(); db.refresh(enc)
            db.add(MedicalRecord(patient_id=p1.id, encounter_id=enc.id, organization_id=org1.id, record_type="progress_note", title="Annual Checkup Note", content="Patient presents for annual checkup. Vitals stable. Mild fatigue reported. Recommended blood work and follow-up in 3 months.", created_by=doctor.id, fhir_id=f"rec-{uuid.uuid4().hex[:10]}"))
            db.add(Condition(patient_id=p1.id, code="E11", name="Type 2 Diabetes Mellitus", clinical_status="active", notes="Managed with metformin.", fhir_id=f"cond-{uuid.uuid4().hex[:10]}"))
            db.add(Allergy(patient_id=p1.id, substance="Penicillin", reaction="Rash", severity="moderate"))
            db.add(Observation(patient_id=p1.id, encounter_id=enc.id, code="2339-0", display="Blood Glucose", value="128", unit="mg/dL", fhir_id=f"obs-{uuid.uuid4().hex[:10]}"))
            db.add(Observation(patient_id=p1.id, encounter_id=enc.id, code="8480-6", display="Blood Pressure", value="130/85", unit="mmHg", fhir_id=f"obs-{uuid.uuid4().hex[:10]}"))
            db.add(Medication(patient_id=p1.id, name="Metformin", dosage="500mg twice daily", status="active", prescribed_by="Dr. John Smith", fhir_id=f"med-{uuid.uuid4().hex[:10]}"))
            db.add(DiagnosticReport(patient_id=p1.id, encounter_id=enc.id, code="LAB-001", title="Basic Metabolic Panel", conclusion="Glucose slightly elevated. Other values within normal range.", status="final", fhir_id=f"dr-{uuid.uuid4().hex[:10]}"))
            db.commit()

        if not db.query(Encounter).filter(Encounter.patient_id == p2.id).first():
            enc2 = Encounter(patient_id=p2.id, practitioner_id=1, organization_id=org1.id, encounter_type="emergency", status="finished", reason="Chest pain", start_time=datetime.utcnow()-timedelta(days=5), notes="Evaluated for chest pain. ECG normal.", fhir_id=f"enc-{uuid.uuid4().hex[:10]}")
            db.add(enc2); db.commit(); db.refresh(enc2)
            db.add(Condition(patient_id=p2.id, code="I10", name="Hypertension", clinical_status="active", notes="On lisinopril.", fhir_id=f"cond-{uuid.uuid4().hex[:10]}"))
            db.add(Medication(patient_id=p2.id, name="Lisinopril", dosage="10mg daily", status="active", prescribed_by="Dr. John Smith", fhir_id=f"med-{uuid.uuid4().hex[:10]}"))
            db.add(Allergy(patient_id=p2.id, substance="NSAIDs", reaction="Stomach upset", severity="mild"))
            db.commit()

        # consent: org1 grants org2 access to p1
        if not db.query(PatientConsent).filter(PatientConsent.patient_id == p1.id, PatientConsent.granted_to_org_id == org2.id).first():
            db.add(PatientConsent(patient_id=p1.id, granted_to_org_id=org2.id, scope="records_read", status="active", purpose="Specialist consultation", created_by=hosp_admin.id))
            db.commit()

        # exchange request
        if not db.query(RecordExchangeRequest).filter(RecordExchangeRequest.patient_id == p1.id, RecordExchangeRequest.requesting_org_id == org2.id).first():
            db.add(RecordExchangeRequest(patient_id=p1.id, requesting_org_id=org2.id, target_org_id=org1.id, requested_by=doctor2.id, status="pending", reason="Cardiology consult requires prior records"))
            db.commit()

        print("Seed complete.")
        print("Demo users (password: Password123!):")
        print(" - admin@medvault.local (Super Admin)")
        print(" - hospital.admin@generalhospital.example (Hospital Admin)")
        print(" - dr.smith@generalhospital.example (Doctor)")
        print(" - nurse.jane@generalhospital.example (Nurse)")
        print(" - records@generalhospital.example (Medical Records Officer)")
        print(" - dr.patel@citymedical.example (Doctor, City Medical Center)")
    finally:
        db.close()

if __name__ == "__main__":
    seed()

