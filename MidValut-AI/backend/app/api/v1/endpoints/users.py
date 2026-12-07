from fastapi import APIRouter, Depends, HTTPException, Request
from sqlalchemy.orm import Session
from typing import List
from app.db.session import get_db
from app.models.user import User, Role, Organization
from app.schemas.auth import UserCreate, UserOut, UserUpdate
from app.schemas.common import OrganizationCreate, OrganizationOut
from app.core.security import get_password_hash, require_roles, get_current_user
from app.services.audit import log_audit
import uuid

router = APIRouter()

def to_out(u: User) -> UserOut:
    return UserOut(id=u.id, email=u.email, full_name=u.full_name, role=u.role.name if u.role else "",
                   organization_id=u.organization_id, organization_name=u.organization.name if u.organization else None,
                   is_active=u.is_active, mfa_enabled=u.mfa_enabled)

@router.get("/users", response_model=List[UserOut])
def list_users(db: Session = Depends(get_db), current=Depends(require_roles("Super Admin", "Hospital Admin"))):
    q = db.query(User)
    if current.role.name == "Hospital Admin":
        q = q.filter(User.organization_id == current.organization_id)
    return [to_out(u) for u in q.order_by(User.id.desc()).all()]

@router.post("/users", response_model=UserOut)
def create_user(payload: UserCreate, request: Request, db: Session = Depends(get_db), current=Depends(require_roles("Super Admin", "Hospital Admin"))):
    if db.query(User).filter(User.email == payload.email).first():
        raise HTTPException(status_code=400, detail="Email already exists")
    role = db.query(Role).filter(Role.name == payload.role).first()
    if not role:
        raise HTTPException(status_code=400, detail="Invalid role")
    if current.role.name == "Hospital Admin":
        if payload.role == "Super Admin":
            raise HTTPException(status_code=403, detail="Cannot create Super Admin")
        payload.organization_id = current.organization_id
    user = User(email=payload.email, full_name=payload.full_name, hashed_password=get_password_hash(payload.password),
                role_id=role.id, organization_id=payload.organization_id, is_active=True)
    db.add(user); db.commit(); db.refresh(user)
    log_audit(db, user_id=current.id, organization_id=current.organization_id, action="user.create", resource_type="user", resource_id=user.id, ip=request.client.host if request.client else None)
    return to_out(user)

@router.patch("/users/{user_id}", response_model=UserOut)
def update_user(user_id: int, payload: UserUpdate, request: Request, db: Session = Depends(get_db), current=Depends(require_roles("Super Admin", "Hospital Admin"))):
    user = db.query(User).filter(User.id == user_id).first()
    if not user: raise HTTPException(status_code=404, detail="User not found")
    if current.role.name == "Hospital Admin" and user.organization_id != current.organization_id:
        raise HTTPException(status_code=403, detail="Cross-organization access denied")
    if payload.full_name is not None: user.full_name = payload.full_name
    if payload.is_active is not None: user.is_active = payload.is_active
    if payload.organization_id is not None and current.role.name == "Super Admin": user.organization_id = payload.organization_id
    if payload.role is not None:
        role = db.query(Role).filter(Role.name == payload.role).first()
        if not role: raise HTTPException(status_code=400, detail="Invalid role")
        user.role_id = role.id
    db.commit(); db.refresh(user)
    log_audit(db, user_id=current.id, organization_id=current.organization_id, action="user.update", resource_type="user", resource_id=user.id, ip=request.client.host if request.client else None)
    return to_out(user)

@router.get("/organizations", response_model=List[OrganizationOut])
def list_orgs(db: Session = Depends(get_db), current=Depends(get_current_user)):
    return db.query(Organization).order_by(Organization.name).all()

@router.post("/organizations", response_model=OrganizationOut)
def create_org(payload: OrganizationCreate, request: Request, db: Session = Depends(get_db), current=Depends(require_roles("Super Admin"))):
    if db.query(Organization).filter(Organization.name == payload.name).first():
        raise HTTPException(status_code=400, detail="Organization exists")
    org = Organization(**payload.model_dump(), fhir_id=f"org-{uuid.uuid4().hex[:10]}")
    db.add(org); db.commit(); db.refresh(org)
    log_audit(db, user_id=current.id, organization_id=current.organization_id, action="organization.create", resource_type="organization", resource_id=org.id)
    return org
