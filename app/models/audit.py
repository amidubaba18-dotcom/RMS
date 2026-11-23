"""Append-only audit log model."""

from __future__ import annotations

from sqlalchemy import (
    BigInteger,
    Column,
    ForeignKey,
    Index,
    Integer,
    JSON,
    String,
    Text,
    text,
)
from sqlalchemy.orm import relationship

from app.db import Base
from app.models.base import DateTime6


class AuditLog(Base):
    __tablename__ = "audit_logs"
    __table_args__ = (
        Index("ix_audit_logs_entity", "entity_type", "entity_id"),
        Index("ix_audit_logs_actor_created", "actor_user_id", "created_at"),
        Index("ix_audit_logs_action_created", "action", "created_at"),
    )

    id = Column(BigInteger, primary_key=True, autoincrement=True)
    actor_user_id = Column(
        Integer, ForeignKey("users.id", ondelete="SET NULL"), nullable=True
    )
    actor_username = Column(String(50))
    action = Column(String(80), nullable=False)
    entity_type = Column(String(50))
    entity_id = Column(String(64))
    summary = Column(String(255))
    changes = Column(JSON)
    ip_address = Column(String(45))
    user_agent = Column(String(255))
    request_id = Column(String(64))
    created_at = Column(
        DateTime6, nullable=False, server_default=text("CURRENT_TIMESTAMP(6)")
    )

    actor = relationship("User", foreign_keys=[actor_user_id])
