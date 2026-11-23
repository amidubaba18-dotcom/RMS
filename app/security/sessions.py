"""Opaque, database-backed session handling."""

from __future__ import annotations

import hashlib
import secrets
from datetime import timedelta

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.config import Settings
from app.models.identity import User, UserSession
from app.utils.dates import utcnow


def new_token() -> str:
    """Return a high-entropy URL-safe token."""
    return secrets.token_urlsafe(32)


def hash_token(raw_token: str) -> str:
    return hashlib.sha256(raw_token.encode("utf-8")).hexdigest()


def create_session(
    session: Session,
    user: User,
    *,
    ip_address: str | None,
    user_agent: str | None,
    settings: Settings,
) -> tuple[str, UserSession]:
    raw_token = new_token()
    now = utcnow()
    record = UserSession(
        token_hash=hash_token(raw_token),
        user_id=user.id,
        csrf_token=new_token(),
        ip_address=ip_address,
        user_agent=(user_agent or "")[:255] or None,
        created_at=now,
        last_seen_at=now,
        expires_at=now + timedelta(hours=settings.session_absolute_hours),
    )
    session.add(record)
    session.flush()
    return raw_token, record


def resolve_session(
    session: Session,
    raw_token: str | None,
    settings: Settings,
    *,
    touch: bool = True,
) -> UserSession | None:
    """Return a live session, revoking it if it expired or went idle."""
    if not raw_token:
        return None
    now = utcnow()
    record = session.execute(
        select(UserSession).where(
            UserSession.token_hash == hash_token(raw_token),
            UserSession.revoked_at.is_(None),
        )
    ).scalar_one_or_none()
    if record is None:
        return None
    if record.expires_at <= now:
        record.revoked_at = now
        record.revoked_reason = "expired"
        return None
    idle_limit = timedelta(minutes=settings.session_idle_minutes)
    if now - record.last_seen_at > idle_limit:
        record.revoked_at = now
        record.revoked_reason = "idle_timeout"
        return None
    if touch:
        record.last_seen_at = now
    return record


def revoke_session(session: Session, record: UserSession, reason: str) -> None:
    if record.revoked_at is None:
        record.revoked_at = utcnow()
        record.revoked_reason = reason


def revoke_all_sessions(
    session: Session, user_id: int, *, reason: str, except_id: int | None = None
) -> int:
    records = session.execute(
        select(UserSession).where(
            UserSession.user_id == user_id,
            UserSession.revoked_at.is_(None),
        )
    ).scalars().all()
    count = 0
    for record in records:
        if except_id is not None and record.id == except_id:
            continue
        revoke_session(session, record, reason)
        count += 1
    return count
