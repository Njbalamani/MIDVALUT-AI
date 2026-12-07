from fastapi import APIRouter, Depends, HTTPException, Request, status
from sqlalchemy.orm import Session
from datetime import datetime, timedelta, timezone
from jose import JWTError

from app.db.session import get_db
from app.models.user import User, RefreshToken, Role
from app.schemas.auth import LoginRequest, Token, TokenRefreshRequest, UserOut
from app.core.security import verify_password, get_password_hash, create_access_token, create_refresh_token, decode_token, get_current_user
from app.services.audit import log_security_event, log_audit
from app.core.config import settings

router = APIRouter()

MAX_FAILED_ATTEMPTS = 5

def user_to_out(u: User) -> UserOut:
    return UserOut(
        id=u.id, email=u.email, full_name=u.full_name,
        role=u.role.name if u.role else "",
        organization_id=u.organization_id,
        organization_name=u.organization.name if u.organization else None,
        is_active=u.is_active, mfa_enabled=u.mfa_enabled
    )

@router.post("/login", response_model=Token)
def login(payload: LoginRequest, request: Request, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.email == payload.email).first()
    ip = request.client.host if request.client else None
    if not user:
        log_security_event(db, event_type="login_failure", email=payload.email, ip=ip, details="unknown user")
        raise HTTPException(status_code=401, detail="Invalid credentials")
    if user.is_locked or not user.is_active:
        log_security_event(db, event_type="login_blocked", user_id=user.id, email=user.email, ip=ip, details="locked or inactive")
        raise HTTPException(status_code=403, detail="Account locked or inactive")
    if not verify_password(payload.password, user.hashed_password):
        user.failed_login_attempts = (user.failed_login_attempts or 0) + 1
        if user.failed_login_attempts >= MAX_FAILED_ATTEMPTS:
            user.is_locked = True
            log_security_event(db, event_type="account_lockout", user_id=user.id, email=user.email, ip=ip, details="too many failed attempts")
        db.commit()
        log_security_event(db, event_type="login_failure", user_id=user.id, email=user.email, ip=ip, details="bad password")
        raise HTTPException(status_code=401, detail="Invalid credentials")
    user.failed_login_attempts = 0
    user.last_login_at = datetime.utcnow()
    db.commit()
    access = create_access_token(str(user.id))
    refresh = create_refresh_token(str(user.id))
    rt = RefreshToken(user_id=user.id, token=refresh, expires_at=datetime.utcnow() + timedelta(days=settings.REFRESH_TOKEN_EXPIRE_DAYS))
    db.add(rt)
    db.commit()
    log_security_event(db, event_type="login_success", user_id=user.id, email=user.email, ip=ip)
    return Token(access_token=access, refresh_token=refresh)

@router.post("/refresh", response_model=Token)
def refresh_token(payload: TokenRefreshRequest, db: Session = Depends(get_db)):
    try:
        data = decode_token(payload.refresh_token)
    except HTTPException:
        raise HTTPException(status_code=401, detail="Invalid refresh token")
    if data.get("type") != "refresh":
        raise HTTPException(status_code=401, detail="Invalid token type")
    rt = db.query(RefreshToken).filter(RefreshToken.token == payload.refresh_token, RefreshToken.revoked == False).first()
    if not rt or rt.expires_at < datetime.utcnow():
        raise HTTPException(status_code=401, detail="Refresh token expired or revoked")
    user = db.query(User).filter(User.id == rt.user_id).first()
    if not user or not user.is_active:
        raise HTTPException(status_code=401, detail="User inactive")
    # rotate
    rt.revoked = True
    access = create_access_token(str(user.id))
    new_refresh = create_refresh_token(str(user.id))
    db.add(RefreshToken(user_id=user.id, token=new_refresh, expires_at=datetime.utcnow() + timedelta(days=settings.REFRESH_TOKEN_EXPIRE_DAYS)))
    db.commit()
    return Token(access_token=access, refresh_token=new_refresh)

@router.post("/logout")
def logout(payload: TokenRefreshRequest, db: Session = Depends(get_db), current=Depends(get_current_user)):
    rt = db.query(RefreshToken).filter(RefreshToken.token == payload.refresh_token, RefreshToken.user_id == current.id).first()
    if rt:
        rt.revoked = True
        db.commit()
    return {"status": "ok"}

@router.get("/me", response_model=UserOut)
def me(current: User = Depends(get_current_user)):
    return user_to_out(current)

