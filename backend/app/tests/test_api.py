import os
os.environ["DATABASE_URL"] = "sqlite:///./test_medvault.db"
os.environ["SECRET_KEY"] = "test-secret"

from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from app.db.session import Base, get_db
from app.models.user import Role, Organization, User
from app.core.security import get_password_hash

engine = create_engine("sqlite:///./test_medvault.db", connect_args={"check_same_thread": False})
TestingSessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False)

def override_get_db():
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()

def setup_db():
    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)
    db = TestingSessionLocal()
    roles = {}
    for name in ["Super Admin","Hospital Admin","Doctor","Nurse","Medical Records Officer","Patient"]:
        r = Role(name=name, description=name)
        db.add(r); db.commit(); db.refresh(r)
        roles[name]=r
    org = Organization(name="Test Hospital", org_type="hospital", fhir_id="org-test")
    db.add(org); db.commit(); db.refresh(org)
    admin = User(email="admin@test.example.com", full_name="Admin", hashed_password=get_password_hash("Password123!"), role_id=roles["Super Admin"].id, organization_id=None, is_active=True)
    doc = User(email="doc@test.example.com", full_name="Doc", hashed_password=get_password_hash("Password123!"), role_id=roles["Doctor"].id, organization_id=org.id, is_active=True)
    mro = User(email="mro@test.example.com", full_name="MRO", hashed_password=get_password_hash("Password123!"), role_id=roles["Medical Records Officer"].id, organization_id=org.id, is_active=True)
    db.add_all([admin, doc, mro]); db.commit()
    db.close()

from app.main import app
app.dependency_overrides[get_db] = override_get_db
client = TestClient(app)

def setup_module():
    setup_db()

def login(email, password="Password123!"):
    r = client.post("/api/v1/auth/login", json={"email": email, "password": password})
    assert r.status_code == 200, r.text
    return r.json()["access_token"]

def auth(email):
    return {"Authorization": f"Bearer {login(email)}"}

def test_login_and_me():
    token = login("admin@test.example.com")
    r = client.get("/api/v1/auth/me", headers={"Authorization": f"Bearer {token}"})
    assert r.status_code == 200
    assert r.json()["email"] == "admin@test.example.com"

def test_create_patient_and_record():
    h = auth("mro@test.example.com")
    orgs = client.get("/api/v1/organizations", headers=h).json()
    org_id = orgs[0]["id"]
    p = client.post("/api/v1/patients", headers=h, json={
        "mrn":"MRN-T1","first_name":"Test","last_name":"Patient","dob":"1990-01-01","gender":"male","organization_id":org_id
    })
    assert p.status_code == 200, p.text
    pid = p.json()["id"]
    rec = client.post("/api/v1/records", headers=h, json={
        "patient_id":pid,"organization_id":org_id,"record_type":"progress_note","title":"Note","content":"Patient stable."
    })
    assert rec.status_code == 200, rec.text
    got = client.get(f"/api/v1/patients/{pid}/records", headers=h)
    assert got.status_code == 200
    assert len(got.json()) == 1

def test_fhir_export_validate():
    h = auth("mro@test.example.com")
    orgs = client.get("/api/v1/organizations", headers=h).json()
    org_id = orgs[0]["id"]
    p = client.post("/api/v1/patients", headers=h, json={"mrn":"MRN-FHIR1","first_name":"FHIR","last_name":"Case","dob":"1988-02-02","gender":"female","organization_id":org_id})
    assert p.status_code == 200, p.text
    pid = p.json()["id"]
    exp = client.get(f"/api/v1/fhir/patient/{pid}/export", headers=h)
    assert exp.status_code == 200
    bundle = exp.json()
    assert bundle["resourceType"] == "Bundle"
    assert len(bundle["entry"]) >= 1
    v = client.post("/api/v1/fhir/validate", headers=h, json={"resourceType":"Patient","id":"x","name":[{"family":"X"}]})
    assert v.status_code == 200
    assert v.json()["valid"] is True

def test_consent_and_exchange_flow():
    db = TestingSessionLocal()
    from app.models.user import Role, Organization, User
    org2 = Organization(name="Org2", org_type="hospital", fhir_id="org-2")
    db.add(org2); db.commit(); db.refresh(org2)
    role = db.query(Role).filter(Role.name=="Hospital Admin").first()
    u2 = User(email="admin2@test.example.com", full_name="Admin2", hashed_password=get_password_hash("Password123!"), role_id=role.id, organization_id=org2.id, is_active=True)
    db.add(u2); db.commit(); db.close()

    h1 = auth("admin@test.example.com")
    h2 = auth("admin2@test.example.com")
    orgs = client.get("/api/v1/organizations", headers=h1).json()
    org1 = [o for o in orgs if o["name"]=="Test Hospital"][0]["id"]
    org2id = [o for o in orgs if o["name"]=="Org2"][0]["id"]
    p = client.post("/api/v1/patients", headers=h1, json={"mrn":"MRN-T2","first_name":"Consent","last_name":"Case","dob":"1980-05-05","gender":"female","organization_id":org1}).json()
    c = client.post("/api/v1/consents", headers=h1, json={"patient_id":p["id"], "granted_to_org_id":org2id, "scope":"records_read", "purpose":"care"})
    assert c.status_code == 200
    g = client.get(f"/api/v1/patients/{p['id']}", headers=h2)
    assert g.status_code == 200
    ex = client.post("/api/v1/exchanges", headers=h2, json={"patient_id":p["id"],"requesting_org_id":org2id,"target_org_id":org1,"reason":"consult"})
    assert ex.status_code == 200, ex.text
    exid = ex.json()["id"]
    res = client.post(f"/api/v1/exchanges/{exid}/resolve", headers=h1, json={"status":"approved","response_notes":"ok"})
    assert res.status_code == 200
    assert res.json()["status"] == "approved"

def test_audit_logs_created():
    h = auth("admin@test.example.com")
    r = client.get("/api/v1/audit-logs", headers=h)
    assert r.status_code == 200
    assert isinstance(r.json(), list)
    assert len(r.json()) > 0

