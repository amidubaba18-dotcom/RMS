"""Users, roles, permissions, sessions and login security."""

from __future__ import annotations

from sqlalchemy import (
    BigInteger,
    Boolean,
    CheckConstraint,
    Column,
    ForeignKey,
    Integer,
    String,
    UniqueConstraint,
    text,
)
from sqlalchemy.orm import relationship

from app.db import Base
from app.models.base import CreatedAtMixin, DateTime6, TimestampMixin


class Role(Base, TimestampMixin):
    __tablename__ = "roles"
    __table_args__ = (
        CheckConstraint(
            "default_clearance BETWEEN 1 AND 4", name="default_clearance_range"
        ),
    )

    id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String(50), nullable=False, unique=True)
    description = Column(String(255))
    is_system = Column(Boolean, nullable=False, default=False, server_default=text("0"))
    department_scoped = Column(
        Boolean, nullable=False, default=False, server_default=text("0")
    )
    default_clearance = Column(
        Integer, nullable=False, default=1, server_default=text("1")
    )
    is_active = Column(Boolean, nullable=False, default=True, server_default=text("1"))

    permissions = relationship(
        "Permission",
        secondary="role_permissions",
        back_populates="roles",
    )
    users = relationship("User", back_populates="role")


class Permission(Base):
    __tablename__ = "permissions"

    id = Column(Integer, primary_key=True, autoincrement=True)
    code = Column(String(80), nullable=False, unique=True)
    name = Column(String(120), nullable=False)
    description = Column(String(255))
    module = Column(String(40), nullable=False)

    roles = relationship(
        "Role",
        secondary="role_permissions",
        back_populates="permissions",
    )


class RolePermission(Base):
    __tablename__ = "role_permissions"

    role_id = Column(
        Integer, ForeignKey("roles.id", ondelete="RESTRICT"), primary_key=True
    )
    permission_id = Column(
        Integer, ForeignKey("permissions.id", ondelete="RESTRICT"), primary_key=True
    )


class User(Base, TimestampMixin):
    __tablename__ = "users"
    __table_args__ = (
        CheckConstraint(
            "clearance_level BETWEEN 1 AND 4", name="clearance_level_range"
        ),
    )

    id = Column(Integer, primary_key=True, autoincrement=True)
    username = Column(String(50), nullable=False, unique=True)
    full_name = Column(String(120), nullable=False)
    email = Column(String(120), nullable=True, unique=True)
    password_hash = Column(String(255), nullable=False)
    role_id = Column(
        Integer, ForeignKey("roles.id", ondelete="RESTRICT"), nullable=False
    )
    department_id = Column(
        Integer, ForeignKey("departments.id", ondelete="RESTRICT"), nullable=True
    )
    clearance_level = Column(Integer, nullable=False, default=1, server_default=text("1"))
    is_active = Column(Boolean, nullable=False, default=True, server_default=text("1"))
    must_change_password = Column(
        Boolean, nullable=False, default=True, server_default=text("1")
    )
    password_changed_at = Column(DateTime6, nullable=True)
    last_login_at = Column(DateTime6, nullable=True)
    failed_login_count = Column(Integer, nullable=False, default=0, server_default=text("0"))
    locked_until = Column(DateTime6, nullable=True)
    deactivated_at = Column(DateTime6, nullable=True)

    role = relationship("Role", back_populates="users")
    department = relationship("Department")
    sessions = relationship("UserSession", back_populates="user")
    login_attempts = relationship("LoginAttempt", back_populates="user")


class UserSession(Base):
    __tablename__ = "user_sessions"

    id = Column(BigInteger, primary_key=True, autoincrement=True)
    token_hash = Column(String(64), nullable=False, unique=True)
    user_id = Column(
        Integer, ForeignKey("users.id", ondelete="RESTRICT"), nullable=False
    )
    csrf_token = Column(String(64), nullable=False)
    ip_address = Column(String(45))
    user_agent = Column(String(255))
    created_at = Column(
        DateTime6, nullable=False, server_default=text("CURRENT_TIMESTAMP(6)")
    )
    last_seen_at = Column(
        DateTime6, nullable=False, server_default=text("CURRENT_TIMESTAMP(6)")
    )
    expires_at = Column(DateTime6, nullable=False)
    revoked_at = Column(DateTime6, nullable=True)
    revoked_reason = Column(String(120))

    user = relationship("User", back_populates="sessions")


class LoginAttempt(Base):
    __tablename__ = "login_attempts"

    id = Column(BigInteger, primary_key=True, autoincrement=True)
    username_attempted = Column(String(50), nullable=False)
    user_id = Column(
        Integer, ForeignKey("users.id", ondelete="SET NULL"), nullable=True
    )
    ip_address = Column(String(45))
    user_agent = Column(String(255))
    success = Column(Boolean, nullable=False, default=False, server_default=text("0"))
    failure_reason = Column(String(120))
    attempted_at = Column(
        DateTime6, nullable=False, server_default=text("CURRENT_TIMESTAMP(6)")
    )

    user = relationship("User", back_populates="login_attempts")


class PasswordResetToken(Base):
    __tablename__ = "password_reset_tokens"

    id = Column(BigInteger, primary_key=True, autoincrement=True)
    user_id = Column(
        Integer, ForeignKey("users.id", ondelete="RESTRICT"), nullable=False
    )
    token_hash = Column(String(64), nullable=False, unique=True)
    expires_at = Column(DateTime6, nullable=False)
    used_at = Column(DateTime6, nullable=True)
    created_by = Column(
        Integer, ForeignKey("users.id", ondelete="SET NULL"), nullable=True
    )
    created_at = Column(
        DateTime6, nullable=False, server_default=text("CURRENT_TIMESTAMP(6)")
    )

    user = relationship("User", foreign_keys=[user_id])
    creator = relationship("User", foreign_keys=[created_by])
