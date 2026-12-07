from fastapi import APIRouter, Depends, HTTPException, Request
from sqlalchemy.orm import Session
from typing import List
from datetime import datetime, timedelta
import io, csv

from fastapi.responses import StreamingResponse
from app.db.session import get_db
from app.core.security import get_current_user, require_roles, verify_password, get_password_hash
from app.models.user import User
from app.models.notification import Notification
from app.models.patient import Patient
from app.models.audit import AuditLog, SecurityEvent
from app.models.clinical import MedicalRecord, Observation, Condition, Medication
from app.schemas.extra import PasswordChangeRequest
from app.services.audit import log_audit, log_security_event

router = APIRouter()

@router.post("/auth/change-password")
def change_password(payload: PasswordChangeRequest, request: Request, db: Session = Depends(get_db), current: User = Depends(get_current_user)):
    if not verify_password(payload.current_password, current.hashed_password):
        raise HTTPException(status_code=400, detail="Current password is incorrect")
    if len(payload.new_password) < 8:
        raise HTTPException(status_code=400, detail="New password must be at least 8 characters")
    current.hashed_password = get_password_hash(payload.new_password)
    db.commit()
    log_security_event(db, event_type="password_changed", user_id=current.id, email=current.email, ip=request.client.host if request.client else None)
    return {"status": "ok"}

@router.get("/notifications")
def list_notifications(db: Session = Depends(get_db), current: User = Depends(get_current_user)):
    q = db.query(Notification).filter((Notification.user_id == current.id) | ((Notification.user_id == None) & (Notification.organization_id == current.organization_id)))
    rows = q.order_by(Notification.created_at.desc()).limit(50).all()
    return [{"id":n.id,"title":n.title,"message":n.message,"type":n.type,"is_read":n.is_read,"link":n.link,"created_at":n.created_at} for n in rows]

@router.post("/notifications/{notif_id}/read")
def mark_read(notif_id: int, db: Session = Depends(get_db), current: User = Depends(get_current_user)):
    n = db.query(Notification).filter(Notification.id == notif_id).first()
    if not n: raise HTTPException(status_code=404, detail="Not found")
    if n.user_id and n.user_id != current.id and current.role.name != "Super Admin":
        raise HTTPException(status_code=403, detail="Access denied")
    n.is_read = True
    db.commit()
    return {"status":"ok"}

@router.post("/notifications/read-all")
def mark_all_read(db: Session = Depends(get_db), current: User = Depends(get_current_user)):
    q = db.query(Notification).filter(Notification.is_read == False).filter((Notification.user_id == current.id) | ((Notification.user_id == None) & (Notification.organization_id == current.organization_id)))
    for n in q.all(): n.is_read = True
    db.commit()
    return {"status":"ok"}

@router.get("/reports/patient-summary/{patient_id}")
def patient_summary_report(patient_id: int, db: Session = Depends(get_db), current: User = Depends(get_current_user)):
    p = db.query(Patient).filter(Patient.id == patient_id).first()
    if not p: raise HTTPException(status_code=404, detail="Patient not found")
    if current.role.name != "Super Admin" and p.organization_id != current.organization_id:
        # allow consented
        from app.models.consent import PatientConsent
        c = db.query(PatientConsent).filter(PatientConsent.patient_id==p.id, PatientConsent.granted_to_org_id==current.organization_id, PatientConsent.status=="active").first()
        if not c: raise HTTPException(status_code=403, detail="Access denied")
    records = db.query(MedicalRecord).filter(MedicalRecord.patient_id==p.id).count()
    conditions = db.query(Condition).filter(Condition.patient_id==p.id).all()
    meds = db.query(Medication).filter(Medication.patient_id==p.id).all()
    obs = db.query(Observation).filter(Observation.patient_id==p.id).order_by(Observation.effective_at.desc()).limit(10).all()
    log_audit(db, user_id=current.id, organization_id=current.organization_id, action="report.patient_summary", resource_type="patient", resource_id=p.id, patient_id=p.id)
    return {
        "patient": {"id":p.id,"mrn":p.mrn,"name":f"{p.first_name} {p.last_name}","dob":str(p.dob),"gender":p.gender,"blood_type":p.blood_type},
        "counts": {"records": records, "conditions": len(conditions), "medications": len(meds), "recent_observations": len(obs)},
        "conditions": [{"name":c.name,"status":c.clinical_status,"code":c.code} for c in conditions],
        "medications": [{"name":m.name,"dosage":m.dosage,"status":m.status} for m in meds],
        "recent_observations": [{"display":o.display,"value":o.value,"unit":o.unit,"date":o.effective_at.isoformat() if o.effective_at else None} for o in obs],
        "generated_at": datetime.utcnow().isoformat(),
        "disclaimer": "This report is an informational summary generated from stored records. It is not a diagnosis."
    }

@router.get("/reports/audit-export")
def export_audit_csv(db: Session = Depends(get_db), current: User = Depends(require_roles("Super Admin","Hospital Admin"))):
    q = db.query(AuditLog)
    if current.role.name != "Super Admin":
        q = q.filter(AuditLog.organization_id == current.organization_id)
    rows = q.order_by(AuditLog.timestamp.desc()).limit(1000).all()
    buf = io.StringIO()
    w = csv.writer(buf)
    w.writerow(["id","timestamp","user_id","organization_id","action","resource_type","resource_id","patient_id","ip_address","details"])
    for r in rows:
        w.writerow([r.id, r.timestamp, r.user_id, r.organization_id, r.action, r.resource_type, r.resource_id, r.patient_id, r.ip_address, (r.details or "").replace("\n"," ")[:500]])
    buf.seek(0)
    log_audit(db, user_id=current.id, organization_id=current.organization_id, action="report.audit_export", resource_type="audit_log")
    return StreamingResponse(iter([buf.getvalue()]), media_type="text/csv", headers={"Content-Disposition":"attachment; filename=audit_logs.csv"})

@router.get("/admin/stats")
def admin_stats(db: Session = Depends(get_db), current: User = Depends(require_roles("Super Admin","Hospital Admin"))):
    # simple admin metrics
    total_users = db.query(User).count() if current.role.name=="Super Admin" else db.query(User).filter(User.organization_id==current.organization_id).count()
    locked = db.query(User).filter(User.is_locked==True)
    if current.role.name != "Super Admin": locked = locked.filter(User.organization_id==current.organization_id)
    locked = locked.count()
    recent_security = db.query(SecurityEvent).order_by(SecurityEvent.timestamp.desc()).limit(10).all()
    return {
        "total_users": total_users,
        "locked_accounts": locked,
        "recent_security_events": [{"event_type":e.event_type,"email":e.email,"timestamp":e.timestamp,"ip_address":e.ip_address} for e in recent_security]
    }
