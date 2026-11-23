"""Authentication, session and password-service tests."""

from __future__ import annotations

from datetime import timedelta

from sqlalchemy import select

from app.models.audit import AuditLog
from app.models.identity import LoginAttempt, Role, User, UserSession
from app.security.passwords import hash_password
from app.security.sessions import (
    create_session,
    hash_token,
    resolve_session,
    revoke_all_sessions,
)
from app.services import auth
from app.utils.dates import utcnow


def _user(db, username: str, role_name: str, password: str) -> User:
    role = db.scalar(select(Role).where(Role.name == role_name))
    user = User(
        username=username,
        full_name=username.title(),
        password_hash=hash_password(password),
        role_id=role.id,
        clearance_level=role.default_clearance,
    )
    db.add(user)
    db.flush()
    return user


def test_successful_login_creates_session_and_audit(seeded, settings):
    user = _user(seeded, "alice", "Records Officer", "OldPassw0rd!")

    result = auth.login(
        seeded,
        "alice",
        "OldPassw0rd!",
        ip_address="10.0.0.5",
        user_agent="pytest",
        settings=settings,
    )

    assert result.succeeded
    assert result.user.id == user.id
    assert result.reason is None
    stored = seeded.scalar(
        select(UserSession).where(UserSession.token_hash == hash_token(result.raw_token))
    )
    assert stored is not None
    assert stored.user_id == user.id
    seeded.flush()
    assert seeded.scalar(
        select(AuditLog).where(AuditLog.action == "login")
    ) is not None
    attempt = seeded.scalar(select(LoginAttempt).where(LoginAttempt.success.is_(True)))
    assert attempt.username_attempted == "alice"


def test_failed_login_increments_counter_and_logs(seeded, settings):
    user = _user(seeded, "bob", "Department Officer", "OldPassw0rd!")

    result = auth.login(
        seeded,
        "bob",
        "WrongPassw0rd!",
        ip_address="10.0.0.6",
        user_agent="pytest",
        settings=settings,
    )

    assert not result.succeeded
    assert result.reason == "invalid_credentials"
    assert user.failed_login_count == 1
    seeded.flush()
    assert seeded.scalar(
        select(AuditLog).where(AuditLog.action == "login_failed")
    ) is not None


def test_repeated_failures_lock_account(seeded, settings):
    user = _user(seeded, "carol", "Department Officer", "OldPassw0rd!")

    for _ in range(settings.login_max_attempts):
        result = auth.login(
            seeded,
            "carol",
            "WrongPassw0rd!",
            ip_address=None,
            user_agent=None,
            settings=settings,
        )

    assert result.reason == "locked"
    assert user.locked_until is not None
    blocked = auth.login(
        seeded,
        "carol",
        "OldPassw0rd!",
        ip_address=None,
        user_agent=None,
        settings=settings,
    )
    assert not blocked.succeeded
    assert blocked.reason == "locked"


def test_inactive_user_cannot_login(seeded, settings):
    user = _user(seeded, "dave", "Records Officer", "OldPassw0rd!")
    user.is_active = False

    result = auth.login(
        seeded,
        "dave",
        "OldPassw0rd!",
        ip_address=None,
        user_agent=None,
        settings=settings,
    )

    assert not result.succeeded
    assert result.reason == "inactive"


def test_resolve_session_enforces_expiry_and_idle_timeout(seeded, settings):
    user = _user(seeded, "erin", "Records Officer", "OldPassw0rd!")
    raw, expired = create_session(
        seeded, user, ip_address=None, user_agent=None, settings=settings
    )
    expired.expires_at = utcnow() - timedelta(seconds=1)
    assert resolve_session(seeded, raw, settings) is None
    assert expired.revoked_reason == "expired"

    raw2, idle = create_session(
        seeded, user, ip_address=None, user_agent=None, settings=settings
    )
    idle.last_seen_at = utcnow() - timedelta(
        minutes=settings.session_idle_minutes + 1
    )
    assert resolve_session(seeded, raw2, settings) is None
    assert idle.revoked_reason == "idle_timeout"


def test_change_password_revokes_other_sessions(seeded, settings):
    user = _user(seeded, "frank", "Records Officer", "OldPassw0rd!")
    _, current = create_session(
        seeded, user, ip_address=None, user_agent=None, settings=settings
    )
    _, other = create_session(
        seeded, user, ip_address=None, user_agent=None, settings=settings
    )

    errors = auth.change_password(
        seeded,
        user,
        "OldPassw0rd!",
        "NewPassw0rd!",
        current_session_id=current.id,
        ip_address=None,
        user_agent=None,
    )

    assert errors == []
    assert user.must_change_password is False
    assert current.revoked_at is None
    assert other.revoked_at is not None


def test_password_reset_token_is_single_use(seeded, settings):
    user = _user(seeded, "grace", "Records Officer", "OldPassw0rd!")
    admin = _user(seeded, "admin2", "System Administrator", "OldPassw0rd!")
    raw = auth.create_password_reset_token(
        seeded, user, created_by=admin, settings=settings
    )
    seeded.flush()

    first_user, errors = auth.consume_password_reset_token(
        seeded, raw, "ResetPassw0rd!", ip_address=None, user_agent=None
    )
    assert errors == []
    assert first_user.id == user.id

    second_user, errors = auth.consume_password_reset_token(
        seeded, raw, "AnotherPassw0rd!", ip_address=None, user_agent=None
    )
    assert second_user is None
    assert errors == ["This reset link is invalid or has expired."]


def test_revoke_all_sessions_skips_excluded_session(seeded, settings):
    user = _user(seeded, "heidi", "Auditor", "OldPassw0rd!")
    _, keep = create_session(
        seeded, user, ip_address=None, user_agent=None, settings=settings
    )
    _, drop = create_session(
        seeded, user, ip_address=None, user_agent=None, settings=settings
    )

    count = revoke_all_sessions(
        seeded, user.id, reason="test", except_id=keep.id
    )

    assert count == 1
    assert keep.revoked_at is None
    assert drop.revoked_at is not None
