"""Password hashing, JWT tokens and role-based access dependencies."""
from __future__ import annotations

from datetime import datetime, timedelta, timezone

import bcrypt
from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from jose import JWTError, jwt
from sqlalchemy import select
from sqlalchemy.orm import Session

from .config import get_settings
from .database import get_db
from .models import User

settings = get_settings()
ALGORITHM = "HS256"
bearer = HTTPBearer(auto_error=False)
ROLES = ("admin", "reviewer", "viewer")


def hash_password(password: str) -> str:
    return bcrypt.hashpw(password.encode()[:72], bcrypt.gensalt()).decode()


def verify_password(password: str, hashed: str) -> bool:
    try:
        return bcrypt.checkpw(password.encode()[:72], hashed.encode())
    except ValueError:
        return False


def create_access_token(user: User) -> str:
    exp = datetime.now(timezone.utc) + timedelta(minutes=settings.access_token_expire_minutes)
    return jwt.encode({"sub": user.email, "role": user.role, "exp": exp}, settings.secret_key, algorithm=ALGORITHM)


def _user_from_token(db: Session, creds: HTTPAuthorizationCredentials | None) -> User | None:
    if not creds:
        return None
    try:
        payload = jwt.decode(creds.credentials, settings.secret_key, algorithms=[ALGORITHM])
    except JWTError:
        return None
    user = db.scalar(select(User).where(User.email == payload.get("sub")))
    return user if user and user.is_active else None


def current_user_optional(creds: HTTPAuthorizationCredentials | None = Depends(bearer), db: Session = Depends(get_db)) -> User | None:
    return _user_from_token(db, creds)


def current_user(user: User | None = Depends(current_user_optional)) -> User:
    if not user:
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "Please sign in", headers={"WWW-Authenticate": "Bearer"})
    return user


def reader(user: User | None = Depends(current_user_optional)) -> User | None:
    """Read access: open when PUBLIC_READ=true, otherwise requires any signed-in user."""
    if not settings.public_read and not user:
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "Please sign in", headers={"WWW-Authenticate": "Bearer"})
    return user


def reviewer(user: User = Depends(current_user)) -> User:
    if user.role not in ("admin", "reviewer"):
        raise HTTPException(status.HTTP_403_FORBIDDEN, "Reviewer or admin role required")
    return user


def admin(user: User = Depends(current_user)) -> User:
    if user.role != "admin":
        raise HTTPException(status.HTTP_403_FORBIDDEN, "Admin role required")
    return user
