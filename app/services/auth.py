"""Authentication, password and account-security services."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import timedelta

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.config import Settings
from app.models.identity import (
    LoginAttempt,
    PasswordResetToken,
    User,
    UserSession,
)
from app.security.passwords import (
    hash_password,
    validate_password_policy,
    verify_password,
)
from app.security.sessions import (
    create_session,
    hash_token,
    new_token,
    revoke_all_sessions,
    revoke_session,
)
from app.services.audit import record_audit
from app.utils.dates import utcnow


@dataclass(frozen=True)
class LoginResult:
    user: User | None
    session: UserSession | None
    raw_token: str | None
    reason: str | None

    @property
    def succeeded(self) -> bool:
        return self.raw_token is not None


def _client_ip(ip_address: str | None) -> str | None:
    return (ip_address or "")[:45] or None


def login(
    session: Session,
    username: str,
    password: str,
    *,
    ip_address: str | None,
    user_agent: str | None,
    settings: Settings,
) -> LoginResult:
    """Verify credentials and open a session. Caller commits the transaction."""
    now = utcnow()
    attempted = (username or "").strip()
    user = session.execute(
        select(User).where(func.lower(User.username) == attempted.lower())
    ).scalar_one_or_none()

    password_ok = bool(
        user and verify_password(password, user.password_hash)
    )
    reason: str | None = None

    if password_ok and user is not None:
        if not user.is_active:
            reason = "inactive"
        elif user.locked_until and user.locked_until > now:
            reason = "locked"
        else:
            user.failed_login_count = 0
            user.locked_until = None
            user.last_login_at = now
            session.add(
                LoginAttempt(
                    username_attempted=attempted[:50],
                    user_id=user.id,
                    ip_address=_client_ip(ip_address),
                    user_agent=(user_agent or "")[:255] or None,
                    success=True,
                    attempted_at=now,
                )
            )
            raw_token, user_session = create_session(
                session,
                user,
                ip_address=ip_address,
                user_agent=user_agent,
                settings=settings,
            )
            record_audit(
                session,
                actor_id=user.id,
                actor_username=user.username,
                action="login",
                entity_type="user",
                entity_id=user.id,
                summary="Successful sign-in",
                ip_address=ip_address,
                user_agent=user_agent,
            )
            return LoginResult(user, user_session, raw_token, None)
    else:
        reason = "invalid_credentials"
        if user is not None:
            user.failed_login_count += 1
            if user.failed_login_count >= settings.login_max_attempts:
                user.locked_until = now + timedelta(
                    minutes=settings.login_lockout_minutes
                )
                reason = "locked"

    session.add(
        LoginAttempt(
            username_attempted=attempted[:50],
            user_id=user.id if user is not None else None,
            ip_address=_client_ip(ip_address),
            user_agent=(user_agent or "")[:255] or None,
            success=False,
            failure_reason=reason,
            attempted_at=now,
        )
    )
    if user is not None:
        record_audit(
            session,
            actor_id=user.id,
            actor_username=user.username,
            action="login_failed",
            entity_type="user",
            entity_id=user.id,
            summary=f"Failed sign-in: {reason}",
            ip_address=ip_address,
            user_agent=user_agent,
        )
    return LoginResult(None, None, None, reason)


def logout(
    session: Session,
    user_session: UserSession,
    *,
    ip_address: str | None,
    user_agent: str | None,
) -> None:
    revoke_session(session, user_session, "logout")
    record_audit(
        session,
        actor_id=user_session.user_id,
        actor_username=user_session.user.username,
        action="logout",
        entity_type="user",
        entity_id=user_session.user_id,
        summary="Signed out",
        ip_address=ip_address,
        user_agent=user_agent,
    )


def change_password(
    session: Session,
    user: User,
    current_password: str,
    new_password: str,
    *,
    current_session_id: int | None,
    ip_address: str | None,
    user_agent: str | None,
) -> list[str]:
    errors: list[str] = []
    if not verify_password(current_password, user.password_hash):
        errors.append("Current password is incorrect.")
    errors.extend(validate_password_policy(new_password))
    if errors:
        return errors

    user.password_hash = hash_password(new_password)
    user.must_change_password = False
    user.password_changed_at = utcnow()
    user.failed_login_count = 0
    user.locked_until = None
    revoke_all_sessions(
        session,
        user.id,
        reason="password_changed",
        except_id=current_session_id,
    )
    record_audit(
        session,
        actor_id=user.id,
        actor_username=user.username,
        action="password_changed",
        entity_type="user",
        entity_id=user.id,
        summary="Password changed by user",
        ip_address=ip_address,
        user_agent=user_agent,
    )
    return []


def create_password_reset_token(
    session: Session,
    user: User,
    *,
    created_by: User,
    settings: Settings,
) -> str:
    raw_token = new_token()
    session.add(
        PasswordResetToken(
            user_id=user.id,
            token_hash=hash_token(raw_token),
            expires_at=utcnow()
            + timedelta(minutes=settings.password_reset_token_minutes),
            created_by=created_by.id,
        )
    )
    record_audit(
        session,
        actor_id=created_by.id,
        actor_username=created_by.username,
        action="password_reset_requested",
        entity_type="user",
        entity_id=user.id,
        summary=f"One-time reset link created for {user.username}",
    )
    return raw_token


def consume_password_reset_token(
    session: Session,
    raw_token: str,
    new_password: str,
    *,
    ip_address: str | None,
    user_agent: str | None,
) -> tuple[User | None, list[str]]:
    now = utcnow()
    token = session.execute(
        select(PasswordResetToken).where(
            PasswordResetToken.token_hash == hash_token(raw_token),
            PasswordResetToken.used_at.is_(None),
        )
    ).scalar_one_or_none()
    if token is None or token.expires_at <= now:
        return None, ["This reset link is invalid or has expired."]

    errors = validate_password_policy(new_password)
    if errors:
        return None, errors

    user = session.get(User, token.user_id)
    if user is None or not user.is_active:
        return None, ["This account is no longer available."]

    user.password_hash = hash_password(new_password)
    user.must_change_password = False
    user.password_changed_at = now
    user.failed_login_count = 0
    user.locked_until = None
    token.used_at = now
    session.flush()
    revoke_all_sessions(session, user.id, reason="password_reset")
    record_audit(
        session,
        actor_id=None,
        actor_username=user.username,
        action="password_reset_completed",
        entity_type="user",
        entity_id=user.id,
        summary="Password reset link used",
        ip_address=ip_address,
        user_agent=user_agent,
    )
    return user, []
