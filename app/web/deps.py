"""FastAPI dependencies for web routes."""

from __future__ import annotations

from fastapi import Depends, Form, HTTPException, Request, status
from sqlalchemy.orm import Session

from app.db import get_db
from app.models.identity import User, UserSession
from app.security.authorization import require_permission
from app.security.csrf import verify_csrf_token


def get_current_user(request: Request) -> User:
    user = getattr(request.state, "user", None)
    if user is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED, detail="Authentication required"
        )
    return user


def get_current_session(request: Request) -> UserSession:
    record = getattr(request.state, "user_session", None)
    if record is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED, detail="Authentication required"
        )
    return record


def require_csrf(
    request: Request,
    csrf_token: str = Form(..., alias="csrf_token"),
) -> None:
    record: UserSession = get_current_session(request)
    if not verify_csrf_token(record.csrf_token, csrf_token):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN, detail="Invalid CSRF token"
        )


def permission_dependency(code: str):
    def _dependency(
        request: Request,
        user: User = Depends(get_current_user),
        db: Session = Depends(get_db),
    ) -> User:
        require_permission(db, user, code)
        return user

    return _dependency
