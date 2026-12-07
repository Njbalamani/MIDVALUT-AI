from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from typing import Optional
from app.db.session import get_db
from app.core.security import get_current_user, require_roles
from app.models.audit import AuditLog, SecurityEvent
from app.models.user import User

router = APIRouter()

@router.get("/audit-logs")
def list_audit_logs(
    action: Optional[str] = None, patient_id: Optional[int] = None, user_id: Optional[int] = None,
    limit: int = Query(200, le=500), db: Session = Depends(get_db),
    current: User = Depends(require_roles("Super Admin","Hospital Admin","Medical Records Officer"))
):
    q = db.query(AuditLog)
    if current.role.name != "Super Admin":
        q = q.filter(AuditLog.organization_id == current.organization_id)
    if action: q = q.filter(AuditLog.action.contains(action))
    if patient_id: q = q.filter(AuditLog.patient_id == patient_id)
    if user_id: q = q.filter(AuditLog.user_id == user_id)
    rows = q.order_by(AuditLog.timestamp.desc()).limit(limit).all()
    return [{
        "id": r.id, "user_id": r.user_id, "organization_id": r.organization_id, "action": r.action,
        "resource_type": r.resource_type, "resource_id": r.resource_id, "patient_id": r.patient_id,
        "ip_address": r.ip_address, "details": r.details, "timestamp": r.timestamp
    } for r in rows]

@router.get("/security-events")
def list_security_events(limit: int = Query(200, le=500), db: Session = Depends(get_db),
                         current: User = Depends(require_roles("Super Admin","Hospital Admin"))):
    q = db.query(SecurityEvent)
    # hospital admin sees own org users' events via email match is limited; show all for super admin, else filter by known users
    if current.role.name != "Super Admin":
        # filter to users in org
        from app.models.user import User as U
        user_ids = [u.id for u in db.query(U).filter(U.organization_id == current.organization_id).all()]
        q = q.filter(SecurityEvent.user_id.in_(user_ids or [-1]))
    rows = q.order_by(SecurityEvent.timestamp.desc()).limit(limit).all()
    return [{"id":r.id,"event_type":r.event_type,"user_id":r.user_id,"email":r.email,"ip_address":r.ip_address,"details":r.details,"timestamp":r.timestamp} for r in rows]
