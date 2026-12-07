from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from sqlalchemy import func
from app.db.session import get_db
from app.core.security import get_current_user
from app.models.patient import Patient
from app.models.user import Organization, User
from app.models.clinical import MedicalRecord
from app.models.document import MedicalDocument, DocumentProcessingJob
from app.models.consent import RecordExchangeRequest
from app.models.audit import AuditLog, SecurityEvent

router = APIRouter()

@router.get("/dashboard/stats")
def dashboard_stats(db: Session = Depends(get_db), current: User = Depends(get_current_user)):
    org_filter = None
    if current.role.name != "Super Admin":
        org_filter = current.organization_id

    def scoped(query, col):
        if org_filter is not None:
            return query.filter(col == org_filter)
        return query

    total_patients = scoped(db.query(func.count(Patient.id)), Patient.organization_id).scalar() or 0
    total_orgs = db.query(func.count(Organization.id)).scalar() or 0
    total_records = scoped(db.query(func.count(MedicalRecord.id)), MedicalRecord.organization_id).scalar() or 0
    docs_query = db.query(func.count(MedicalDocument.id))
    if org_filter is not None: docs_query = docs_query.filter(MedicalDocument.organization_id == org_filter)
    total_documents = docs_query.scalar() or 0
    processed_docs = db.query(func.count(MedicalDocument.id)).filter(MedicalDocument.status == "processed")
    if org_filter is not None: processed_docs = processed_docs.filter(MedicalDocument.organization_id == org_filter)
    processed_docs = processed_docs.scalar() or 0
    pending_exchanges_q = db.query(func.count(RecordExchangeRequest.id)).filter(RecordExchangeRequest.status == "pending")
    if org_filter is not None:
        from sqlalchemy import or_
        pending_exchanges_q = pending_exchanges_q.filter(or_(RecordExchangeRequest.requesting_org_id==org_filter, RecordExchangeRequest.target_org_id==org_filter))
    pending_exchanges = pending_exchanges_q.scalar() or 0

    # processing stats
    proc_stats = []
    for status in ["uploaded","processing","processed","failed"]:
        q = db.query(func.count(MedicalDocument.id)).filter(MedicalDocument.status == status)
        if org_filter is not None: q = q.filter(MedicalDocument.organization_id == org_filter)
        proc_stats.append({"status": status, "count": q.scalar() or 0})

    # recent activity
    aq = db.query(AuditLog)
    if org_filter is not None: aq = aq.filter(AuditLog.organization_id == org_filter)
    recent = aq.order_by(AuditLog.timestamp.desc()).limit(8).all()
    recent_activity = [{"action": r.action, "resource_type": r.resource_type, "timestamp": r.timestamp, "user_id": r.user_id} for r in recent]

    # security events summary
    sq = db.query(SecurityEvent)
    if org_filter is not None:
        user_ids = [u.id for u in db.query(User).filter(User.organization_id == org_filter).all()]
        sq = sq.filter(SecurityEvent.user_id.in_(user_ids or [-1]))
    sec_recent = sq.order_by(SecurityEvent.timestamp.desc()).limit(5).all()
    security_events = [{"event_type": r.event_type, "email": r.email, "timestamp": r.timestamp} for r in sec_recent]

    # monthly records (simple)
    from sqlalchemy import extract
    monthly = []
    for m in range(1, 13):
        q = db.query(func.count(MedicalRecord.id)).filter(extract('month', MedicalRecord.created_at) == m)
        if org_filter is not None: q = q.filter(MedicalRecord.organization_id == org_filter)
        monthly.append({"month": m, "count": q.scalar() or 0})

    return {
        "total_patients": total_patients,
        "total_organizations": total_orgs,
        "total_records": total_records,
        "total_documents": total_documents,
        "processed_documents": processed_docs,
        "pending_exchanges": pending_exchanges,
        "document_processing_stats": proc_stats,
        "recent_activity": recent_activity,
        "security_events": security_events,
        "monthly_records": monthly,
    }
